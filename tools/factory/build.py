"""ODDLIGHT factory: one compact spec (factory/specs/<id>.json) -> a full stills-2.5D production (productions/<id>/).

    python tools/factory/build.py factory/specs/<id>.json             # write project.json, assets.json, scene module
    python tools/factory/build.py factory/specs/<id>.json --fetch     # also download the photos (+ sha256 into assets)
    python tools/factory/build.py factory/specs/<id>.json --fetch --depth <python>   # also depth maps (Depth-Anything-V2-Small)
    python tools/factory/build.py --check factory/specs/<id>.json     # lint only (no files written)

Spec format: see factory/README.md. Every shot needs a public-domain/CC0 image (Wikimedia Commons file name or direct URL)
and the claims it states; every claim needs sources. The look, camera, sound and captions are filled in here so a spec
stays short (writing one costs few tokens). Nothing is ever published by this tool."""
from __future__ import annotations

import argparse, hashlib, json, re, subprocess, sys, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
UA = "ODDLIGHT-factory/1.0 (stills documentary engine; public-domain images only)"
OK_LICENSES = ("public domain", "cc0", "pd-")
MOVES = [("push", 1, 1), ("locked", 1, 0), ("drift", 1, 1), ("arc", -1, 1), ("push", 1, 1), ("drift", -1, 1), ("locked", 1, 0), ("arc", 1, 1)]
WPS = 2.55  # Kokoro words per second at speed 1.0 (measured on 001-006)
CHORDS = {"dark": [["D2", "A2", "D3"], ["Bb1", "F2", "D3"], ["G1", "D2", "Bb2"]],
          "wonder": [["C2", "G2", "E3"], ["A1", "E2", "C3"], ["F1", "C2", "A2"]],
          "tense": [["E2", "B2", "E3"], ["C2", "G2", "E3"], ["D2", "A2", "F3"]]}


def lint(spec: dict) -> list[str]:
    errs = []
    for k in ("id", "title", "topic", "shots", "claims", "sources"):
        if k not in spec:
            errs.append(f"missing '{k}'")
    if errs:
        return errs
    if not re.fullmatch(r"f\d{3}-[a-z0-9-]{2,50}", spec["id"]):
        errs.append("id must look like f001-some-topic")
    src = {s["id"] for s in spec["sources"]}
    cl = {c["id"]: c for c in spec["claims"]}
    for c in spec["claims"]:
        if not c.get("sources") or any(s not in src for s in c["sources"]):
            errs.append(f"claim {c['id']}: needs known sources")
        if c.get("status", "verified") != "verified":
            errs.append(f"claim {c['id']}: status must be 'verified' before rendering")
    if not 4 <= len(spec["shots"]) <= 14:
        errs.append("4-14 shots")
    for i, sh in enumerate(spec["shots"]):
        img = sh.get("image", {})
        if not (img.get("commons") or img.get("url")):
            errs.append(f"shot {i+1}: image needs 'commons' or 'url'")
        if not any(x in img.get("license", "").lower() for x in OK_LICENSES):
            errs.append(f"shot {i+1}: license must be public domain or CC0 (got '{img.get('license')}')")
        if not img.get("credit") or not img.get("page"):
            errs.append(f"shot {i+1}: image needs 'credit' and 'page' (where the licence was checked)")
        for c in sh.get("claims", []):
            if c not in cl:
                errs.append(f"shot {i+1}: unknown claim {c}")
        if not sh.get("text", "").strip():
            errs.append(f"shot {i+1}: empty text")
        pop = sh.get("pop")
        if pop:
            if not pop.get("text") or len(pop["text"]) > 14:
                errs.append(f"shot {i+1}: pop.text needs 1-14 characters")
            if pop.get("sub") and len(pop["sub"]) > 26:
                errs.append(f"shot {i+1}: pop.sub max 26 characters")
            if not pop.get("says") or find_phrase(sh["text"], pop["says"]) is None:
                errs.append(f"shot {i+1}: pop.says must be a phrase of the shot's text")
    if spec.get("style", "kinetic") not in ("kinetic", "documentary"):
        errs.append("style must be 'kinetic' or 'documentary'")
        if re.search(r"\d", sh.get("text", "")):
            errs.append(f"shot {i+1}: write numbers in words (the aligner needs words, not digits)")
        if re.search(r"\bpoint (one|two|three|four|five|six|seven|eight|nine|zero) (one|two|three|four|five|six|seven|eight|nine|zero)\b", sh.get("text", ""), re.I):
            errs.append(f"shot {i+1}: avoid two-digit decimals like 'one point three two' (Whisper writes them as digits); round them in words")
    words = sum(len(s["text"].split()) for s in spec["shots"])
    if not 60 <= words <= 330:
        errs.append(f"narration is {words} words (60-330)")
    return errs


def _norm(w: str) -> str:
    return re.sub(r"[^a-z0-9'-]", "", w.lower())


def find_phrase(text: str, phrase: str) -> int | None:
    """Index of the first word of `phrase` inside `text` (punctuation/case-insensitive), or None."""
    tw, pw = [_norm(w) for w in text.split()], [_norm(w) for w in phrase.split()]
    for i in range(len(tw) - len(pw) + 1):
        if tw[i:i + len(pw)] == pw:
            return i
    return None


def split_shot(text: str, pop: dict | None) -> list[str]:
    """Kinetic pacing: cut a shot into 1-2 parts (a new framing every ~2-3 s). A pop phrase starts its own part (so its
    slam, sound hit and shake land on a cut); otherwise split at the clause break nearest the middle."""
    words = text.split()
    if pop:
        k = find_phrase(text, pop["says"])
        if k and 3 <= k <= len(words) - 2:
            return [" ".join(words[:k]), " ".join(words[k:])]
        if k:
            return [text]
    if len(words) < 9:
        return [text]
    mid = len(words) / 2
    breaks = [i + 1 for i, w in enumerate(words[:-3]) if i >= 3 and w[-1] in ",.;:?!"]
    k = min(breaks, key=lambda b: abs(b - mid)) if breaks else None
    if k is None or abs(k - mid) > len(words) * 0.3:
        k = round(mid)
    return [" ".join(words[:k]), " ".join(words[k:])]


# kinetic look: (move, amount, dir) for the first and second part of each shot; transitions between shots
K_MOVES = [(("punch", 0.28, 1), ("drift", 0.24, -1)), (("pullback", 0.26, 1), ("punch", 0.26, -1)),
           (("drift", 0.26, 1), ("push", 0.24, 1)), (("punch", 0.30, -1), ("arc", 0.20, 1))]
K_TRANSITIONS = [("zoomin", 0.30), ("wipeleft", 0.24), ("fadewhite", 0.20), ("slideup", 0.24), ("circleopen", 0.28), ("smoothup", 0.26)]


def image_url(img: dict, width: int = 1920) -> str:
    if img.get("url"):
        return img["url"]
    name = img["commons"].removeprefix("File:").replace(" ", "_")
    return f"https://commons.wikimedia.org/wiki/Special:FilePath/{urllib.parse.quote(name)}?width={width}"


def fetch(url: str, dest: Path) -> None:
    """Download an image, retrying transient failures but failing fast on bad source URLs.

    Wikimedia can rate-limit bursts (429), so retry rate limits and network errors.
    Permanent client errors such as 404 and ordinary 403 responses need a corrected
    source, not another 20 minutes of retries.
    """
    import random
    retryable_statuses = {408, 425, 429, 500, 502, 503, 504}
    for attempt in range(9):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            if len(data) < 20_000:
                raise RuntimeError(f"suspiciously small download ({len(data)} bytes)")
            dest.write_bytes(data)
            return
        except urllib.error.HTTPError as e:
            headers = e.headers or {}
            rate_limited_403 = e.code == 403 and (
                bool(headers.get("Retry-After")) or headers.get("X-RateLimit-Remaining") == "0"
            )
            if e.code not in retryable_statuses and not rate_limited_403:
                raise RuntimeError(
                    f"permanent HTTP {e.code} downloading {url}; verify the source URL "
                    "and that the image is publicly accessible"
                ) from e
            error = e
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
            error = e
        if attempt == 8:
            raise RuntimeError(f"download failed after {attempt + 1} attempts for {url}: {error}") from error
        time.sleep(min(300, 10 * 2 ** attempt) + random.uniform(0, 10))


def build(spec: dict, do_fetch: bool, depth_py: str | None) -> Path:
    pid, d = spec["id"], ROOT / "productions" / spec["id"]
    (d / "scenes").mkdir(parents=True, exist_ok=True); (d / "stills").mkdir(exist_ok=True)
    (d / "scenes" / "still.js").write_text("// stills-2.5D shot (engine/three/lib/stills.js), generated by tools/factory/build.py\n"
                                           "import { buildStill } from 'oddlight/stills.js';\nexport async function build(a) { return buildStill(a); }\n")
    imgs = []
    for i, sh in enumerate(spec["shots"]):
        f = d / "stills" / f"s{i+1:02d}.jpg"
        if do_fetch and not f.exists():
            fetch(image_url(sh["image"]), f); time.sleep(4)
        imgs.append(f)
    if depth_py and do_fetch:
        subprocess.run([depth_py, str(ROOT / "tools/stills/depth.py")] + [str(f) for f in imgs], check=True)
    sys.path.insert(0, str(ROOT / "tools" / "stills"))
    from depth import depth_path  # noqa: E402
    kinetic = spec.get("style", "kinetic") == "kinetic"
    scenes, speed = [], spec.get("speed", 1.04 if kinetic else 0.96)
    overlays, cues = list(spec.get("overlays", [])), []
    for i, sh in enumerate(spec["shots"]):
        dep = depth_path(imgs[i]).name if imgs[i].exists() else f"s{i+1:02d}.depth.png"
        base = {"module": "scenes/still.js", "claims": sh.get("claims", [])}
        if not kinetic:
            mv, dr, hh = MOVES[(i + spec.get("move_offset", 0)) % len(MOVES)]
            cam = sh.get("camera") or {"move": mv, "amount": 0.028 if mv == "push" else 0.03, "dir": dr, "handheld": hh}
            scenes.append({**base, "id": f"s{i+1:02d}", "beat": "DOC", "text": sh["text"], "lead": 0.6 if i == 0 else 0.35, "tail": sh.get("tail", 0.7),
                           "transition_out": {"type": "fade", "d": 0.0417},
                           "params": {"image": f"stills/{imgs[i].name}", "depth": f"stills/{dep}", "crop_x": sh.get("crop_x", 0.5),
                                      "relief": sh.get("relief", 0.1), "camera": cam, "focus": {"depth": sh.get("focus", 0.55)},
                                      "seed": 11 + 7 * i, "subframes": 2}})
            continue
        pop = sh.get("pop")
        parts = split_shot(sh["text"], pop)
        moves = K_MOVES[(i + spec.get("move_offset", 0)) % len(K_MOVES)]
        last_shot = i == len(spec["shots"]) - 1
        for j, txt in enumerate(parts):
            sid = f"s{i+1:02d}" + ("" if j == 0 else "b")
            mv, amt, dr = moves[j % 2]
            cx = min(0.8, max(0.2, sh.get("crop_x", 0.5) + (0 if j == 0 else (0.14 if dr > 0 else -0.14))))
            cam = {"move": mv, "amount": amt, "dir": dr, "handheld": 1}
            lead = 0.3 if (i == 0 and j == 0) else (0.12 if j == 0 else 0.06)
            tail = (sh.get("tail", 1.0) if last_shot else 0.32) if j == len(parts) - 1 else 0.1
            if pop and find_phrase(txt, pop["says"]) == 0:          # the pop lands on this cut: slam + hit + shake
                cam = {"move": "punch", "amount": 0.32, "dir": dr, "handheld": 1, "snap": 0.2,
                       "shake": [{"at": lead + 0.02, "amp": 26, "d": 0.5}]}
                overlays.append({"type": "big", "text": pop["text"], **({"sub": pop["sub"]} if pop.get("sub") else {}), "slam": True,
                                 "at": {"scene_start": sid, "offset": lead}, "until": {"scene_start": sid, "offset": lead + 2.2},
                                 "voices": {"scene": sid, "text": pop["says"]}})
                cues += [{"preset": "boom", "at": {"scene_start": sid, "offset": lead}, "level": 0.8},
                         {"preset": "crack", "at": {"scene_start": sid, "offset": lead}, "level": 0.55}]
            if j == 0 and i > 0:                                    # a short whoosh into every new photo
                tr_d = K_TRANSITIONS[(i - 1 + spec.get("move_offset", 0)) % len(K_TRANSITIONS)][1]
                cues.append({"preset": "whoosh", "at": {"scene_start": sid, "offset": -tr_d}, "d": 0.55, "fi": 0.3, "st": 0.3, "fo": 0.25, "level": 0.9})
            if j < len(parts) - 1:
                tr = {"type": "fade", "d": 0.0417}                  # hard cut inside a shot
            elif last_shot:
                tr = {"type": "fade", "d": 0.0417}
            else:
                kind, tdur = K_TRANSITIONS[(i + spec.get("move_offset", 0)) % len(K_TRANSITIONS)]
                tr = {"type": kind, "d": tdur}
            scenes.append({**base, "id": sid, "beat": "DOC", "text": txt, "lead": lead, "tail": tail, "transition_out": tr,
                           "params": {"image": f"stills/{imgs[i].name}", "depth": f"stills/{dep}", "crop_x": cx,
                                      "relief": sh.get("relief", 0.13), "camera": cam, "focus": {"depth": sh.get("focus", 0.55)},
                                      "seed": 11 + 7 * i + 3 * j, "subframes": 2}})
    if kinetic:
        hook = (spec.get("packaging") or {}).get("first_frame_text")
        if hook:
            first = scenes[0]["id"]
            overlays.append({"type": "hook", "text": hook.upper(), "at": {"t": 0.0}, "until": {"scene_start": scenes[1]["id"], "offset": -0.05}})
    credits = sorted({sh["image"]["credit"] for sh in spec["shots"]})
    footer = ["Photographs: " + "; ".join(credits) + " (public domain)", "Depth-animated stills · not original footage · AI narration"]
    scenes.append({"id": "end", "beat": "END", "text": "", "lead": 0, "tail": 1.6, "transition_out": None,
                   "module": "builtin:endcard", "non_factual": True, "params": {"footer": footer}})
    words = sum(len(s["text"].split()) for s in spec["shots"])
    est = words / (WPS * speed) + sum(s["lead"] + s["tail"] for s in scenes)
    chords = CHORDS.get(spec.get("mood", "dark"), CHORDS["dark"])
    project = {
        "schema_version": 1, "id": pid, "customer_id": "oddlight", "topic": spec["topic"], "title": spec["title"],
        "target_audience": "short-form documentary viewers", "series": spec.get("series", "STILL HERE"),
        "format": {"aspect_ratio": "9:16", "width": 1080, "height": 1920, "fps": 24,
                   "target_duration_s": [round(max(15, est * 0.7)), round(min(178, est * 1.4))]},
        "narration": {"provider": "kokoro", "voice": spec.get("voice", "bm_george"), "lang": spec.get("lang", "en-gb"),
                      "speed": speed, "aligner": "whisper", "pronunciations": spec.get("pronunciations", {})},
        "visual": {"renderer": "threejs", "style": ("stills-2.5D kinetic (factory): fast cuts, punch-ins, pop captions" if kinetic else
                                                    "stills-2.5D v1 (factory): public-domain photographs, depth-displaced, LOOK_V1"),
                   "grade": ({"grain": 0, "vignette": "PI/7", "contrast": 1.07, "saturation": 1.14, "bloom": 0.0} if kinetic else
                             {"grain": 0, "vignette": "PI/12", "contrast": 1.0, "saturation": 1.0, "bloom": 0.0})},
        "editorial_rules": {"phrase_once": not kinetic, "one_hero_per_beat": False},
        "captions": {"style": "kinetic" if kinetic else "plain"},
        "brand": {"caption_style": ({"size": 132, "margin_v": 600, "box_alpha": 0.0, "outline": 7, "shadow": 3} if kinetic else
                                    {"size": 56, "margin_v": 420, "box_alpha": 0.0, "outline": 3, "shadow": 2})},
        "overlays": overlays,
        "sound": {"bed": {"preset": "drone_bed", "level": 0.35 if kinetic else 0.55}, "pad": None, "seed": 7, "loudness": "two_pass",
                  "cues": cues, "true_peak_target": -2.2},
        "music": {"provider": "synth", "master_db": -26, "end_fade_s": 2.0, "hits": [], "sections": (
            [{"from": {"t": 0.0}, "chords": chords, "chord_s": 3.0, "level": 0.42, "brightness": 0.35}] if kinetic else
            [{"from": {"t": 0.0}, "chords": [[chords[0][0]]], "chord_s": 8, "level": 0.0, "brightness": 0.1},
             {"from": {"scene_start": "s02"}, "chords": chords, "chord_s": 6.0, "level": 0.32, "brightness": 0.12}])},
        "sources": spec["sources"],
        "claims": [{**c, "status": "verified"} for c in spec["claims"]],
        "cover": {"scene": spec.get("cover", {}).get("scene", "s01"), "frame": 24, "lines": spec.get("cover", {}).get("lines", [spec["title"]]),
                  "y": 300, "size": 80},
        "publishing": {"enabled": False, "platforms": {}},
        "packaging": spec.get("packaging", {}),
        "qc": {"loudness_lufs": -14.0, "true_peak_max_dbtp": -1.5, "max_caption_chars": 24},
        "budget": {"max_paid_eur": 0},
        "scenes": scenes,
    }
    (d / "project.json").write_text(json.dumps(project, indent=1, ensure_ascii=False) + "\n")
    base = json.loads((ROOT / "productions/006-deep-coral/assets.json").read_text())["assets"]
    assets = [a for a in base if not a["id"].startswith("photo-")]
    for i, sh in enumerate(spec["shots"]):
        img = sh["image"]
        a = {"id": f"photo-s{i+1:02d}", "file": f"productions/{pid}/stills/{imgs[i].name} (git-ignored, fetched by the factory)",
             "origin": "third_party", "source_url": img["page"], "creator": img["credit"], "license": img["license"],
             "commercial_use": True, "attribution": "credited in end card and description", "acquired": time.strftime("%Y-%m-%d"),
             "verification": "verified", "evidence": img.get("evidence", f"licence field on {img['page']}")}
        if imgs[i].exists():
            a["sha256"] = hashlib.sha256(imgs[i].read_bytes()).hexdigest()
        assets.append(a)
    (d / "assets.json").write_text(json.dumps({"schema": "oddlight-asset-register/1", "assets": assets}, indent=1, ensure_ascii=False) + "\n")
    return d


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("spec"); ap.add_argument("--check", action="store_true"); ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--depth", help="python interpreter with torch+transformers for depth maps")
    a = ap.parse_args(argv)
    spec = json.loads(Path(a.spec).read_text())
    errs = lint(spec)
    if errs:
        print("SPEC PROBLEMS:\n- " + "\n- ".join(errs)); return 1
    if a.check:
        print(f"ok {spec['id']}"); return 0
    print(build(spec, a.fetch, a.depth)); return 0


if __name__ == "__main__":
    sys.exit(main())
