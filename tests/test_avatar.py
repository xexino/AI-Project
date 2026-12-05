from pathlib import Path
from unittest.mock import patch

import pytest

from engine.avatar import generate
from engine.util import EngineError


def test_generate_rejects_missing_inputs(tmp_path):
    home = tmp_path / "SadTalker"
    home.mkdir()
    (home / "inference.py").write_text("# stub")
    with pytest.raises(EngineError, match="portrait not found"):
        generate(tmp_path / "missing.png", tmp_path / "voice.wav", tmp_path / "out.mp4", home)


def test_generate_requires_sadtalker_checkout(tmp_path):
    image = tmp_path / "portrait.png"
    audio = tmp_path / "voice.wav"
    image.write_bytes(b"image")
    audio.write_bytes(b"audio")
    with pytest.raises(EngineError, match="inference.py not found"):
        generate(image, audio, tmp_path / "out.mp4", tmp_path / "missing")


def test_generate_requires_mp4_output(tmp_path):
    home = tmp_path / "SadTalker"
    home.mkdir()
    (home / "inference.py").write_text("# stub")
    image = tmp_path / "portrait.png"
    audio = tmp_path / "voice.wav"
    image.write_bytes(b"image")
    audio.write_bytes(b"audio")
    with pytest.raises(EngineError, match="\.mp4"):
        generate(image, audio, tmp_path / "out.mov", home)


def test_generate_builds_sadtalker_command_and_writes_disclosure(tmp_path):
    home = tmp_path / "SadTalker"
    home.mkdir()
    (home / "inference.py").write_text("# stub")
    image = tmp_path / "portrait.png"
    audio = tmp_path / "voice.wav"
    image.write_bytes(b"image")
    audio.write_bytes(b"audio")
    output = tmp_path / "delivery" / "avatar.mp4"

    def fake_run(command, **kwargs):
        if command[0].endswith("ffmpeg"):
            Path(command[-1]).write_bytes(b"wav")
        elif command[1].endswith("inference.py"):
            results = Path(command[command.index("--result_dir") + 1])
            (results / "2026_12_05_12.00.00.mp4").write_bytes(b"video")
            assert "--still" in command
            assert command[command.index("--preprocess") + 1] == "full"
            assert "--enhancer" in command
            assert "gfpgan" in command
        return None

    with patch("engine.avatar.shutil.which", return_value="/usr/bin/ffmpeg"), patch(
        "engine.avatar.subprocess.run", side_effect=fake_run
    ):
        result = generate(image, audio, output, home, python="python3.8", enhancer="gfpgan")

    assert result.read_bytes() == b"video"
    metadata = output.with_suffix(".json").read_text()
    assert '"ai_generated": true' in metadata
    assert '"engine": "SadTalker"' in metadata
