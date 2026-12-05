"""Classic-movies pipeline: picture-only clip scenes (builtin:clip) and the legal/editorial spec lint."""
import copy
import importlib.util
import json
import subprocess
from pathlib import Path

from conftest import ROOT, needs_ffmpeg
from test_pipeline import produce

_spec = importlib.util.spec_from_file_location("movies_build", ROOT / "tools/movies/build.py")
movies = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(movies)

SPEC = json.loads((ROOT / "factory/movies/m001-the-general.json").read_text())


def test_example_specs_pass_lint():
    for f in sorted((ROOT / "factory/movies").glob("m*.json")):
        assert movies.lint(json.loads(f.read_text())) == [], f.name


def test_lint_enforces_public_domain_source_and_citations():
    s = copy.deepcopy(SPEC)
    s["film"]["year"] = 1931
    s["film"]["source"]["url"] = "https://example.com/film.mp4"
    s["shots"][1]["claims"] = []
    s["shots"][2]["text"] += " 42"
    errs = " | ".join(movies.lint(s))
    assert "film.year" in errs and "film.source.url" in errs and "non_factual" in errs and "numbers in words" in errs
    g = copy.deepcopy(SPEC)
    g["film"]["year"], g["film"]["pd_basis"] = 1950, "US government work (17 U.S.C. 105)"
    assert movies.lint(g) == []


@needs_ffmpeg
def test_clip_scene_renders_picture_only_through_the_engine(mini):
    clip = mini / "clips" / "a.mp4"
    clip.parent.mkdir()
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=320x240:r=24:d=1.5", "-f", "lavfi",
                    "-i", "sine=f=440:d=1.5", "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(clip)], check=True)
    p = json.loads((mini / "project.json").read_text())
    p["scenes"][0]["module"] = "builtin:clip"
    p["scenes"][0]["params"] = {"source": "clips/a.mp4", "framing": "fit",
                                "camera": {"move": "punch", "amount": 0.2, "shake": [{"at": 0.2, "amp": 10, "d": 0.3}]}}
    (mini / "project.json").write_text(json.dumps(p))
    assert produce(mini, until="visuals") == 0
    tl = json.loads((mini / "work/timeline.json").read_text())
    seg = next(s for s in tl["scenes"] if s["id"] == p["scenes"][0]["id"])
    frames = sorted((mini / "work/frames" / seg["id"]).glob("f*.png"))
    assert len(frames) == round(seg["clip"] * p["format"]["fps"])   # held on the last frame if the narration is longer
