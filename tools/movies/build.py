"""ODDLIGHT classic movies: one spec (factory/movies/<id>.json) -> a kinetic vertical edit of a public-domain film.

    python tools/movies/build.py --check factory/movies/<id>.json   # lint only (legal + editorial rules)
    python tools/movies/build.py factory/movies/<id>.json --fetch   # cut the clips from the archive copy, write the production
    python -m engine produce --project productions/<id>

Legal guardrails (enforced here, see factory/movies/README.md):
- only films public domain in the US: published before 1931, or a US-government work; the spec records why, and where it
  was checked; the copy comes from the Internet Archive or the Library of Congress;
- PICTURE ONLY: clips are cut with `-an` (restorations often add copyrighted scores); our own synth score is added;
- the film is credited in the end card and the sidecar; captions name the film, never a studio logo or brand;
- every factual line cites a source that was read; shots that only describe the action are marked `non_factual`.
Nothing is ever published by this tool."""
from __future__ import annotations

import argparse, hashlib, json, re, subprocess, sys, time, urllib.parse
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
import importlib.util  # noqa: E402
_fs = importlib.util.spec_from_file_location("factory_build", ROOT / "tools/factory/build.py")
_fb = importlib.util.module_from_spec(_fs); _fs.loader.exec_module(_fb)
CHORDS, WPS, find_phrase = _fb.CHORDS, _fb.WPS, _fb.find_phrase

PD_YEAR_LIMIT = 1931            # US: works published before 1931 are public domain (as of 1 January 2026)
HOSTS = ("archive.org", "loc.gov")
MOVES = ["punch", "push", "drift", "pullback"]
TRANSITIONS = [("fade", 0.0417), ("fade", 0.0417), ("zoomin", 0.25), ("fade", 0.0417), ("wipeleft", 0.22), ("fade", 0.0417)]


def est_seconds(text: str, speed: float) -> float:
    return len(text.split()) / (WPS * speed)


def lint(spec: dict) -> list[str]:
    errs = [f"missing '{k}'" for k in ("id", "title", "topic", "film", "shots", "claims", "sources", "packaging") if k not in spec]
    if errs:
        return errs
    if not re.fullmatch(r"m\d{3}-[a-z0-9-]{2,50}", spec["id"]):
        errs.append("id must look like m001-some-film")
    f = spec["film"]
    for k in ("title", "year", "credit", "pd_basis", "pd_checked", "source"):
        if not f.get(k):
            errs.append(f"film.{k} is required")
    if errs:
        return errs
    gov = "us government work" in f["pd_basis"].lower()
    if not (isinstance(f["year"], int) and (f["year"] < PD_YEAR_LIMIT or gov)):
        errs.append(f"film.year must be < {PD_YEAR_LIMIT} (US public domain) unless pd_basis says 'US government work'")
    if not all(str(u).startswith("https://") for u in f["pd_checked"]):
        errs.append("film.pd_checked: https URLs where the PD status / release date was verified")
    src = f["source"]
    for k in ("url", "page"):
        host = urllib.parse.urlparse(src.get(k, "")).hostname or ""
        if not any(host == h or host.endswith("." + h) for h in HOSTS):
            errs.append(f"film.source.{k} must be on the Internet Archive or the Library of Congress")
    sids = {s["id"] for s in spec["sources"]}
    cl = {c["id"] for c in spec["claims"]}
    for c in spec["claims"]:
        if not c.get("sources") or any(s not in sids for s in c["sources"]):
            errs.append(f"claim {c['id']}: needs known sources")
        if c.get("status", "verified") != "verified":
            errs.append(f"claim {c['id']}: status must be 'verified'")
    if not 4 <= len(spec["shots"]) <= 14:
        errs.append("4-14 shots")
    speed = spec.get("speed", 1.02)
    for i, sh in enumerate(spec["shots"], 1):
        t = sh.get("text", "")
        if not t.strip():
            errs.append(f"shot {i}: empty text")
        if re.search(r"\d", t):
            errs.append(f"shot {i}: write numbers in words")
        if not sh.get("claims") and not sh.get("non_factual"):
            errs.append(f"shot {i}: cite claims, or mark it non_factual (describes the action only)")
        for c in sh.get("claims", []):
            if c not in cl:
                errs.append(f"shot {i}: unknown claim {c}")
        c = sh.get("clip") or {}
        if not isinstance(c.get("in"), (int, float)) or not isinstance(c.get("out"), (int, float)) or c["out"] - c["in"] < 1.5:
            errs.append(f"shot {i}: clip needs numeric 'in' < 'out' (seconds in the source file, at least 1.5 s)")
        elif est_seconds(t, speed) > (c["out"] - c["in"]) + 1.5:
            errs.append(f"shot {i}: narration (~{est_seconds(t, speed):.1f} s) is much longer than its clip ({c['out'] - c['in']:.1f} s)")
        pop = sh.get("pop")
        if pop:
            if not pop.get("text") or len(pop["text"]) > 14:
                errs.append(f"shot {i}: pop.text needs 1-14 characters")
            if pop.get("sub") and len(pop["sub"]) > 26:
                errs.append(f"shot {i}: pop.sub max 26 characters")
            if not pop.get("says") or find_phrase(t, pop["says"]) is None:
                errs.append(f"shot {i}: pop.says must be a phrase of the shot's text")
    words = sum(len(s["text"].split()) for s in spec["shots"])
    if not 90 <= words <= 190:
        errs.append(f"narration is {words} words (90-190 for 45-75 s)")
    if len(spec["shots"][0]["text"].split()) > 14:
        errs.append("hook (shot 1) must be 14 words or fewer")
    pk = spec["packaging"]
    for k in ("first_frame_text", "caption", "hashtags", "pinned_comment"):
        if not pk.get(k):
            errs.append(f"packaging.{k} is required")
    if f["title"].lower() not in (pk.get("caption", "") + pk.get("pinned_comment", "")).lower():
        errs.append("packaging must credit the film by title (caption or pinned comment)")
    return errs


def _w(x: str) -> str:
    return x.lower().strip(".,!?;:\"'")


def pop_anchor(text: str, says: str, sid: str) -> dict:
    """Word anchor for a pop: the first word of `says` that occurs only once in the shot (the engine matches the first
    occurrence), offset back by the estimated time of the words before it inside the phrase."""
    words, sw = [_w(x) for x in text.split()], says.split()
    for k, x in enumerate(sw):
        if words.count(_w(x)) == 1:
            return {"word": _w(x), "scene": sid, "offset": round(-est_seconds(" ".join(sw[:k]), 1.0), 2) if k else 0.0}
    return {"scene_start": sid, "offset": 0.3}


def ffprobe_ok(p: Path) -> bool:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True)
    return r.returncode == 0 and r.stdout.strip() not in ("", "N/A") and float(r.stdout) > 1.0


def cut(url: str, t_in: float, t_out: float, dest: Path) -> None:
    """Cut [t_in, t_out] of the remote file, picture only (-an), without downloading the whole film (HTTP range seek)."""
    tmp = dest.with_suffix(".part.mp4")
    for attempt in range(5):
        r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{t_in:.3f}", "-i", url,
                            "-t", f"{t_out - t_in:.3f}", "-an", "-sn", "-dn", "-map", "0:v:0", "-c:v", "libx264", "-crf", "16",
                            "-preset", "veryfast", "-pix_fmt", "yuv420p", str(tmp)], capture_output=True, text=True)
        if r.returncode == 0 and ffprobe_ok(tmp):
            tmp.rename(dest)
            return
        time.sleep(10 * 2 ** attempt)
    raise RuntimeError(f"could not cut {url} [{t_in}-{t_out}]: {r.stderr[-400:]}")


def detect_crop(clip: Path) -> str | None:
    """Most common cropdetect window (removes black letterbox/pillarbox bars of the print)."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(clip), "-vf", "cropdetect=limit=40:round=2:reset=0", "-f", "null", "-"],
                       capture_output=True, text=True)
    found = re.findall(r"crop=(\d+:\d+:\d+:\d+)", r.stderr)
    return Counter(found).most_common(1)[0][0] if found else None


def has_audio(clip: Path) -> bool:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(clip)],
                       capture_output=True, text=True)
    return bool(r.stdout.strip())


def build(spec: dict, do_fetch: bool) -> Path:
    pid, d = spec["id"], ROOT / "productions" / spec["id"]
    (d / "clips").mkdir(parents=True, exist_ok=True)
    f, url = spec["film"], spec["film"]["source"]["url"]
    clips, meta = [], {}
    for i, sh in enumerate(spec["shots"], 1):
        c = d / "clips" / f"s{i:02d}.mp4"
        if do_fetch and not c.exists():
            cut(url, sh["clip"]["in"], sh["clip"]["out"], c)
        if c.exists():
            if has_audio(c):                     # guardrail: never carry the source's soundtrack
                raise SystemExit(f"{c.name} has an audio stream; clips must be picture only")
            meta[c.name] = {"crop": f.get("source_crop") or detect_crop(c), "sha256": hashlib.sha256(c.read_bytes()).hexdigest()}
        clips.append(c)
    if do_fetch:
        (d / "clips" / "clips.json").write_text(json.dumps(meta, indent=1) + "\n")
    elif (d / "clips" / "clips.json").exists():
        meta = {**json.loads((d / "clips" / "clips.json").read_text()), **meta}

    speed = spec.get("speed", 1.02)
    scenes, overlays, cues = [], [], []
    n = len(spec["shots"])
    for i, sh in enumerate(spec["shots"]):
        sid, last, m = f"s{i+1:02d}", i == n - 1, meta.get(clips[i].name, {})
        mv = sh.get("camera") or MOVES[(i + spec.get("move_offset", 0)) % len(MOVES)]
        amt = {"punch": 0.22, "push": 0.12, "pullback": 0.14, "drift": 0.16, "locked": 0.0}.get(mv, 0.12)
        cam = {"move": mv, "amount": amt, "dir": -1 if i % 2 else 1}
        lead = 0.3 if i == 0 else 0.1
        pop = sh.get("pop")
        extra = {}
        if pop:                                      # the pop lands on its spoken word: slam + hit + jolt
            anc = pop_anchor(sh["text"], pop["says"], sid)
            cam["shake"] = [{"word": anc["word"], "offset": anc["offset"], "amp": 22, "d": 0.5}]
            extra["uses_words"] = True               # the clip renderer resolves the jolt from the scene's word timings
            overlays.append({"type": "big", "text": pop["text"], **({"sub": pop["sub"]} if pop.get("sub") else {}), "slam": True,
                             "at": anc, "until": {**anc, "offset": round(anc["offset"] + 2.2, 2)},
                             "voices": {"scene": sid, "text": pop["says"]}})
            cues += [{"preset": "boom", "at": anc, "level": 0.8}, {"preset": "crack", "at": anc, "level": 0.5}]
        kind, td = ("fade", 0.0417) if last else TRANSITIONS[i % len(TRANSITIONS)]
        if i > 0 and TRANSITIONS[(i - 1) % len(TRANSITIONS)][0] != "fade":
            cues.append({"preset": "whoosh", "at": {"scene_start": sid, "offset": -0.25}, "d": 0.55, "fi": 0.3, "st": 0.3, "fo": 0.25, "level": 0.8})
        params = {"source": f"clips/{clips[i].name}", "in": 0, "framing": sh.get("framing", spec.get("framing", "fit")),
                  "crop_x": sh.get("crop_x", 0.5), "camera": cam, "sha256": m.get("sha256")}
        if m.get("crop"):
            params["source_crop"] = m["crop"]
        scenes.append({"id": sid, "beat": "DOC", "text": sh["text"], "lead": lead, "tail": sh.get("tail", 1.0 if last else 0.25),
                       "transition_out": {"type": kind, "d": td}, "module": "builtin:clip", "claims": sh.get("claims", []),
                       **({"non_factual": True} if sh.get("non_factual") else {}), **extra, "params": params})
    hook = spec["packaging"].get("first_frame_text")
    if hook:
        overlays.append({"type": "hook", "text": hook.upper(), "at": {"t": 0.0}, "until": {"scene_start": scenes[1]["id"], "offset": -0.05}})
    footer = [f"Film: {f['credit']}", f"Picture only, from {f['source']['page']}",
              "New synth score · AI narration · not affiliated with any rights holder"]
    scenes.append({"id": "end", "beat": "END", "text": "", "lead": 0, "tail": 1.8, "transition_out": None,
                   "module": "builtin:endcard", "non_factual": True, "params": {"footer": footer}})
    words = sum(len(s["text"].split()) for s in spec["shots"])
    est = words / (WPS * speed) + sum(s["lead"] + s["tail"] for s in scenes)
    chords = CHORDS.get(spec.get("mood", "tense"), CHORDS["tense"])
    project = {
        "schema_version": 1, "id": pid, "customer_id": "oddlight", "topic": spec["topic"], "title": spec["title"],
        "target_audience": "short-form film history viewers", "series": spec.get("series", "ONE TAKE"),
        "format": {"aspect_ratio": "9:16", "width": 1080, "height": 1920, "fps": 24,
                   "target_duration_s": [round(max(30, est * 0.7)), round(min(90, est * 1.4))]},
        "narration": {"provider": "kokoro", "voice": spec.get("voice", "am_michael"), "lang": spec.get("lang", "en-us"),
                      "speed": speed, "aligner": "whisper", "pronunciations": spec.get("pronunciations", {})},
        "visual": {"renderer": "threejs", "style": "classic movies kinetic: public-domain film footage (picture only), punch-ins, pop captions",
                   "grade": {"grain": 0, "vignette": "PI/7", "contrast": 1.06, "saturation": 1.0, "bloom": 0.0}},
        "editorial_rules": {"phrase_once": False, "one_hero_per_beat": False},
        "captions": {"style": "kinetic"},
        "brand": {"caption_style": {"size": 124, "margin_v": 560, "box_alpha": 0.0, "outline": 7, "shadow": 3}},
        "overlays": overlays,
        "sound": {"bed": None, "pad": None, "seed": 7, "loudness": "two_pass", "cues": cues, "true_peak_target": -2.2},
        "music": {"provider": "synth", "master_db": -24, "end_fade_s": 2.0, "hits": [], "sections": [
            {"from": {"t": 0.0}, "chords": chords, "chord_s": 3.0, "level": 0.42, "brightness": 0.35}]},
        "sources": spec["sources"],
        "claims": [{**c, "status": "verified"} for c in spec["claims"]],
        "cover": {"scene": spec.get("cover", {}).get("scene", "s01"), "frame": 24, "lines": spec.get("cover", {}).get("lines", [spec["title"]]),
                  "y": 300, "size": 80},
        "publishing": {"enabled": False, "platforms": {}},
        "packaging": spec["packaging"],
        "qc": {"loudness_lufs": -14.0, "true_peak_max_dbtp": -1.5, "max_caption_chars": 24},
        "budget": {"max_paid_eur": 0},
        "scenes": scenes,
    }
    (d / "project.json").write_text(json.dumps(project, indent=1, ensure_ascii=False) + "\n")
    base = json.loads((ROOT / "productions/006-deep-coral/assets.json").read_text())["assets"]
    assets = [a for a in base if not a["id"].startswith("photo-")]
    for i, c in enumerate(clips):
        sh = spec["shots"][i]
        a = {"id": f"film-s{i+1:02d}", "file": f"productions/{pid}/clips/{c.name} (git-ignored, cut by tools/movies/build.py)",
             "origin": "third_party", "source_url": f["source"]["page"], "creator": f["credit"],
             "license": f"Public domain in the US: {f['pd_basis']}", "commercial_use": True,
             "attribution": "film credited in end card and description", "acquired": time.strftime("%Y-%m-%d"),
             "verification": "verified", "evidence": "; ".join(f["pd_checked"]),
             "notes": f"picture only (audio stripped), source {sh['clip']['in']}-{sh['clip']['out']} s of {f['source']['url']}"}
        if meta.get(c.name, {}).get("sha256"):
            a["sha256"] = meta[c.name]["sha256"]
        assets.append(a)
    (d / "assets.json").write_text(json.dumps({"schema": "oddlight-asset-register/1", "assets": assets}, indent=1, ensure_ascii=False) + "\n")
    return d


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("spec"); ap.add_argument("--check", action="store_true"); ap.add_argument("--fetch", action="store_true")
    a = ap.parse_args(argv)
    spec = json.loads(Path(a.spec).read_text())
    errs = lint(spec)
    if errs:
        print("SPEC PROBLEMS:\n- " + "\n- ".join(errs)); return 1
    if a.check:
        print(f"ok {spec['id']}"); return 0
    print(build(spec, a.fetch)); return 0


if __name__ == "__main__":
    sys.exit(main())
