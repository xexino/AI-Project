"""Visual generation: render every scene to a PNG frame sequence, scene by scene, resumably.

Per-scene fingerprint = scene module + project scene libraries + engine 3D libraries + duration/format/params.
A scene whose frames are complete and whose fingerprint matches is skipped; a partially rendered scene with the
same fingerprint resumes from its first missing frame; a scene whose inputs changed is re-rendered from zero."""
from __future__ import annotations

import json
import os
import re
import shutil
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ..pipeline import Context
from ..providers.render import THREE_DIR
from ..util import EngineError, atomic_write_text, fingerprint, hash_tree


IMPORT_RE = re.compile(r"""(?:import|export)[^'"]*?from\s*['"]([^'"]+)['"]|import\(\s*['"]([^'"]+)['"]\s*\)""")


def scene_dependencies(project_dir: Path, module: str) -> list[Path]:
    """The scene module plus every local file it imports, transitively ('oddlight/x.js' -> engine/three/lib/x.js).
    The host page and renderer are always included. 'three' itself is pinned by package-lock."""
    if module.startswith("builtin:"):
        start = THREE_DIR / "builtin" / f"{module.split(':', 1)[1]}.js"
    else:
        start = project_dir / module
    seen: set[Path] = set()
    todo = [start.resolve()]
    while todo:
        f = todo.pop()
        if f in seen or not f.is_file():
            continue
        seen.add(f)
        for a, b in IMPORT_RE.findall(f.read_text(encoding="utf-8")):
            spec = a or b
            if spec.startswith("oddlight/"):
                todo.append((THREE_DIR / "lib" / spec.split("/", 1)[1]).resolve())
            elif spec.startswith("."):
                todo.append((f.parent / spec).resolve())
    return sorted(seen) + [THREE_DIR / "index.html", THREE_DIR / "render.mjs"]


def scene_fingerprint(ctx: Context, s: dict, clip: float) -> str:
    p = ctx.project
    deps = scene_dependencies(p.scene_dir, s["module"])
    parts = [s["module"], hash_tree(deps), round(clip, 4), p.fmt["fps"], p.fmt["width"], p.fmt["height"], s.get("params", {})]
    if s.get("references"):                      # reference images + metadata are dependencies of the scenes they guide
        parts.append(_registry(ctx).fingerprint_parts(s["references"]))
    return fingerprint(*parts)


def _registry(ctx: Context):
    from ..references import load_registry
    if "_registry" not in ctx.options:
        ctx.options["_registry"] = load_registry(ctx.project)
    return ctx.options["_registry"]


def reuse_frames(ctx: Context, sid: str, fp: str, n: int, dest: Path) -> bool:
    """Copy (hard-link when possible) frames from another production whose scene has the identical fingerprint."""
    for rel in ctx.project.data["visual"].get("reuse_frames_from") or []:
        src = (ctx.project.dir / rel).resolve() / "work" / "frames" / sid
        m = src / ".fingerprint"
        if m.is_file() and m.read_text() == fp and len(list(src.glob("f*.png"))) == n:
            if dest.exists():
                shutil.rmtree(dest)
            dest.mkdir(parents=True)
            for f in sorted(src.glob("f*.png")):
                try:
                    os.link(f, dest / f.name)
                except OSError:
                    shutil.copy2(f, dest / f.name)
            atomic_write_text(dest / ".fingerprint", fp)
            ctx.log.info("scene_reused", scene=sid, source=str(src))
            return True
    return False


def suspicious_frames(d: Path, ratio: float = 0.1) -> list[Path]:
    """Frames far smaller than the scene's median size: a renderer that silently produced blank images. A uniformly
    small scene (a flat end card) has a small median, so it is not flagged."""
    frames = sorted(d.glob("f*.png"))
    if len(frames) < 3:
        return []
    sizes = sorted(f.stat().st_size for f in frames)
    median = sizes[len(sizes) // 2]
    return [f for f in frames if f.stat().st_size < ratio * median]


def scene_words(tl: dict, seg: dict) -> list[dict]:
    return [{"word": w["word"], "start": round(w["start"] - seg["start"], 3), "end": round(w["end"] - seg["start"], 3)}
            for w in tl.get("words", []) if w["scene"] == seg["id"]]


def scene_timeline(tl: dict, seg: dict) -> dict:
    """For scenes with "uses_timeline": true (one continuous world rendered across several narration beats):
    the scene's start on the global timeline plus every scene start and narrated word in global seconds, so the
    module can place the camera at global time t0 + t and key events to words in any beat."""
    return {"t0": round(seg["start"], 4), "duration": tl["duration"],
            "scenes": [{"id": x["id"], "start": round(x["start"], 4), "slot": round(x["slot"], 4)} for x in tl["scenes"]],
            "words": [{"word": w["word"], "scene": w["scene"], "start": w["start"], "end": w["end"]} for w in tl.get("words", [])]}


def scene_inputs(ctx: Context, tl: dict, seg: dict) -> dict:
    """The scene definition with every per-render parameter resolved (words, global timeline, references)."""
    s = dict(ctx.project.scene(seg["id"]))
    if s.get("uses_words"):
        s["params"] = {**s.get("params", {}), "words": scene_words(tl, seg)}
    if s.get("uses_timeline"):
        s["params"] = {**s.get("params", {}), "timeline": scene_timeline(tl, seg)}
    s["params"] = scene_params(ctx, s)
    return s


def scene_params(ctx: Context, s: dict) -> dict:
    """Brand defaults for the builtin end card (wordmark, tagline, colours), overridden by the scene's own params.
    Scenes that list visual references receive the project's visual look and the references' guidance."""
    if s["module"] == "builtin:endcard":
        return {**(ctx.project.data["brand"].get("endcard") or {}), **s.get("params", {})}
    params = s.get("params", {})
    if s.get("references"):
        params = {**params, "refs": _registry(ctx).scene_guidance(s["references"])}
        if ctx.project.data["visual"].get("look"):
            params["look"] = ctx.project.data["visual"]["look"]
    return params


def config(ctx: Context) -> dict:
    tl = json.loads(ctx.work("timeline.json").read_text()) if ctx.work("timeline.json").exists() else {}
    out = {}
    for seg in tl.get("scenes", []):
        s = scene_inputs(ctx, tl, seg)
        out[s["id"]] = scene_fingerprint(ctx, s, seg["clip"])
    return out


def visuals(ctx: Context) -> dict:
    p = ctx.project
    fps, w, h = p.fmt["fps"], p.fmt["width"], p.fmt["height"]
    tl = json.loads(ctx.work("timeline.json").read_text())
    renderer = ctx.provider("renderer", p.data["visual"].get("renderer", "threejs"))
    ctx.budget.check(renderer.info, 0.0)
    only = set(ctx.options.get("scenes") or [])
    shard = ctx.options.get("shard")                    # "k/N": render only every N-th scene (parallel CI runners);
    sk, sn = (int(x) for x in shard.split("/")) if shard else (0, 1)   # the frames are joined before assembly
    jobs = []
    outputs = {}
    for si, seg in enumerate(tl["scenes"]):
        if si % sn != sk:
            continue
        # "uses_words": scene-local narration word timings; "uses_timeline": the global timeline (continuous worlds)
        s = scene_inputs(ctx, tl, seg)
        n = round(seg["clip"] * fps)
        fp = scene_fingerprint(ctx, s, seg["clip"])
        d = ctx.work("frames", s["id"])
        marker = d / ".fingerprint"
        have = sorted(d.glob("f*.png")) if d.is_dir() else []
        for t in d.glob("*.tmp") if d.is_dir() else []:
            t.unlink()                                   # never trust a partially written frame
        if marker.exists() and marker.read_text() == fp and len(have) == n:
            ctx.log.info("scene_cached", scene=s["id"], frames=n)
        elif reuse_frames(ctx, s["id"], fp, n, d):
            pass
        elif only and s["id"] not in only:
            raise EngineError(f"scene {s['id']} is not rendered/current but was excluded by --scenes")
        else:
            start = 0
            if marker.exists() and marker.read_text() == fp:
                existing = {int(x.stem[1:]) for x in have}
                start = next((i for i in range(n) if i not in existing), n)
                ctx.log.info("scene_resume", scene=s["id"], from_frame=start, of=n)
            else:
                if d.exists():
                    shutil.rmtree(d)
                d.mkdir(parents=True)
                atomic_write_text(marker, fp)
            jobs.append((s, seg, n, d, start))
        outputs[f"frames_{s['id']}"] = {"dir": d, "count": n, "fp": fp}

    def work(job):
        s, seg, n, d, start = job
        t0 = time.time()
        ctx.log.info("scene_render_start", scene=s["id"], frames=n, start=start)
        if s["module"] == "builtin:clip":                # real footage (tools/movies): FFmpeg, no browser
            from ..providers.clip import render_clip
            render_clip(project_dir=p.dir, dur=seg["clip"], fps=fps, width=w, height=h,
                        params=s.get("params", {}), out_dir=d, log=ctx.log)
        else:
            renderer.render(project_dir=p.scene_dir, module=s["module"], dur=seg["clip"], fps=fps, width=w, height=h,
                            params=s.get("params", {}), out_dir=d, start=start, log=ctx.log)
        got = len(list(d.glob("f*.png")))
        if got != n:
            raise EngineError(f"scene {s['id']}: renderer produced {got}/{n} frames")
        bad = suspicious_frames(d)
        if bad:
            for f in bad:
                f.unlink()
            raise EngineError(f"scene {s['id']}: {len(bad)} implausibly small frames (blank renders?) were deleted, "
                              f"first {bad[0].name}; check free disk space and re-run (the scene resumes)")
        secs = round(time.time() - t0, 1)
        ctx.log.info("scene_render_done", scene=s["id"], seconds=secs)
        return s["id"], secs

    timings = ctx.state.get("render_seconds", {})
    with ThreadPoolExecutor(max_workers=int(ctx.options.get("jobs", 2))) as ex:
        for sid, secs in ex.map(work, jobs):
            timings[sid] = secs
            ctx.state.put("render_seconds", timings)
    ctx.budget.record("visuals", renderer.info, sum(o["count"] for o in outputs.values()), "frames")
    return outputs
