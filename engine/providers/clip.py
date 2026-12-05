"""builtin:clip scenes: a stretch of real footage (e.g. a public-domain film) rendered to the scene's PNG frames with FFmpeg.

The picture only: audio is never read (`-an`). The source is a local video file inside the production (fetched and
trimmed by tools/movies/build.py). Framing for 9:16:
  "fit"  - the frame centred over a blurred, darkened copy of itself, `fit_zoom` x the width (default 1.2: a little of
           each side is trimmed, nothing above/below); default for 4:3 films;
  "fill" - a 9:16 crop at `crop_x` (0 = left edge, 1 = right edge).
Camera (kinetic look, all deterministic): punch (fast eased zoom-in), push (slow zoom-in), pullback (zoom-out),
drift (slow sideways pan inside a slight zoom), locked. `shake` adds a decaying jolt at `at` seconds (a pop landing).
If the narration slot is longer than the footage, the last frame is held (tpad)."""
from __future__ import annotations

from pathlib import Path

from ..util import FFMPEG, EngineError, run


def _zoom(move: str, amt: float, dur: float) -> str:
    """Zoom factor z(t) >= 1 as an FFmpeg expression of t (seconds)."""
    D = max(dur, 0.1)
    if move == "punch":
        return f"(1+{amt}*(1-exp(-t*5)))"
    if move == "push":
        return f"(1+{amt}*t/{D:.4f})"
    if move == "pullback":
        return f"(1+{amt}*(1-t/{D:.4f}))"
    if move == "drift":
        return f"(1+{amt * 0.5})"
    return "1"


def shake_time(sh: dict, words: list[dict]) -> float | None:
    """Scene-local seconds of a jolt: `at`, or a narrated `word` (+`offset`) from the scene's word timings (uses_words)."""
    if "word" not in sh:
        return float(sh.get("at", 0))
    for w in words:
        if w["word"].lower().strip(".,!?;:\"'") == sh["word"]:
            return max(0.0, w["start"] + float(sh.get("offset", 0)))
    return None


def clip_filter(params: dict, dur: float, fps: int, w: int, h: int) -> str:
    cam = params.get("camera") or {}
    move, amt, dr = cam.get("move", "push"), float(cam.get("amount", 0.12)), int(cam.get("dir", 1))
    z = _zoom(move, amt, dur)
    pre = params.get("source_crop")                      # remove letterbox/pillarbox bars of the source print
    head = f"crop={pre}," if pre else ""
    fz = float(params.get("fit_zoom", 1.2))             # "fit": picture slightly wider than the frame (sides trimmed)
    if params.get("framing", "fit") == "fill":
        cx = float(params.get("crop_x", 0.5))
        base = (f"{head}scale={w}:{h}:force_original_aspect_ratio=increase,"
                f"crop={w}:{h}:(iw-{w})*{cx:.3f}:(ih-{h})/2,setsar=1")
    else:
        base = (f"{head}split[a][b];[a]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
                f"gblur=sigma=28,eq=brightness=-0.18:saturation=0.6[bg];"
                f"[b]scale=2*trunc({w}*{fz}/2):-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1")
    # zoom by scaling up per frame, then crop back to w x h; drift pans the crop window, shake jolts it
    sx = f"(iw-{w})/2"
    if move == "drift":
        sx = f"(iw-{w})*(0.5+{0.45 * dr}*(t/{max(dur, 0.1):.4f}-0.5))"
    sy = f"(ih-{h})/2"
    for sh in cam.get("shake") or []:
        at, amp, d = shake_time(sh, params.get("words") or []), float(sh.get("amp", 20)), float(sh.get("d", 0.5))
        if at is None:
            continue
        j = f"{amp}*between(t,{at:.3f},{at + d:.3f})*exp(-(t-{at:.3f})*6)"
        sx += f"+{j}*sin(t*70)"
        sy += f"+{j}*cos(t*83)"
    grade = params.get("grade", "eq=contrast=1.08:saturation=1.0")
    return (f"{base},fps={fps},tpad=stop_mode=clone:stop_duration={dur + 1:.3f},"
            f"scale=w='2*trunc({w}*{z}/2)':h='2*trunc({h}*{z}/2)':eval=frame,"
            f"crop={w}:{h}:'max(0,min(iw-{w},{sx}))':'max(0,min(ih-{h},{sy}))'"
            + (f",{grade}" if grade else ""))


def render_clip(*, project_dir: Path, dur: float, fps: int, width: int, height: int, params: dict, out_dir: Path,
                log=None) -> None:
    src = (project_dir / params["source"]).resolve()
    if not src.is_file():
        raise EngineError(f"clip source not found: {params['source']} (run tools/movies/build.py --fetch)")
    n = round(dur * fps)
    out_dir.mkdir(parents=True, exist_ok=True)
    for f in out_dir.glob("f*.png"):                      # always re-render the whole scene (cheap)
        f.unlink()
    cmd = FFMPEG + (["-ss", f"{float(params['in']):.3f}"] if params.get("in") else []) + \
        ["-i", str(src), "-an", "-filter_complex", clip_filter(params, dur, fps, width, height),
         "-frames:v", str(n), "-start_number", "0", str(out_dir / "f%04d.png")]
    run(cmd, log=log)
