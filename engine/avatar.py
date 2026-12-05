"""Audio-driven talking-avatar rendering through an external SadTalker checkout.

The adapter deliberately keeps SadTalker's legacy Python environment isolated from
ODDLIGHT's Python 3.12 environment. It accepts a portrait and an audio file, then
copies the generated MP4 into the requested delivery location.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from .util import EngineError


def generate(
    image: Path,
    audio: Path,
    output: Path,
    sadtalker_home: Path,
    python: str = "python",
    enhancer: str | None = None,
    cpu: bool = False,
) -> Path:
    """Generate a talking-head MP4 from a portrait and narration audio."""
    image, audio = image.expanduser().resolve(), audio.expanduser().resolve()
    home, output = sadtalker_home.expanduser().resolve(), output.expanduser().resolve()
    inference = home / "inference.py"
    if not image.is_file():
        raise EngineError(f"avatar portrait not found: {image}")
    if not audio.is_file():
        raise EngineError(f"avatar audio not found: {audio}")
    if not inference.is_file():
        raise EngineError(f"SadTalker inference.py not found under {home}; see docs/avatar.md")
    if output.suffix.lower() != ".mp4":
        raise EngineError("avatar output must use the .mp4 extension")
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise EngineError("ffmpeg is required to normalize avatar narration audio")
    if enhancer not in (None, "gfpgan", "RestoreFormer"):
        raise EngineError("enhancer must be gfpgan, RestoreFormer, or omitted")

    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="oddlight-avatar-") as temp:
        temp_dir = Path(temp)
        normalized_audio = temp_dir / "narration.wav"
        subprocess.run(
            [ffmpeg, "-y", "-i", str(audio), "-vn", "-ac", "1", "-ar", "16000",
             "-c:a", "pcm_s16le", str(normalized_audio)],
            check=True, capture_output=True, text=True,
        )
        results = temp_dir / "results"
        results.mkdir()
        command = [
            python, str(inference),
            "--driven_audio", str(normalized_audio),
            "--source_image", str(image),
            "--result_dir", str(results),
            "--still",
            "--preprocess", "full",
        ]
        if enhancer:
            command.extend(["--enhancer", enhancer])
        if cpu:
            command.append("--cpu")
        subprocess.run(command, cwd=home, check=True, capture_output=True, text=True)
        generated = sorted(results.glob("*.mp4"), key=lambda p: p.stat().st_mtime)
        if not generated or generated[-1].stat().st_size == 0:
            raise EngineError("SadTalker finished without producing a non-empty MP4")
        shutil.copy2(generated[-1], output)

    metadata = {
        "ai_generated": True,
        "generation_type": "audio_driven_talking_avatar",
        "engine": "SadTalker",
        "audio_source": "user_supplied_or_engine_narration",
        "portrait_filename": image.name,
        "disclosure": "AI-generated talking-avatar animation. Use only portraits and voices you own or are authorized to use.",
    }
    output.with_suffix(".json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    return output
