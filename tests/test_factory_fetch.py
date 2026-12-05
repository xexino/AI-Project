"""Regression tests for the factory image downloader's retry policy."""
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "factory"))
import build  # noqa: E402


def test_fetch_fails_fast_for_permanent_404(tmp_path, monkeypatch):
    sleeps = []
    def fail(*args, **kwargs):
        raise HTTPError("https://example.test/missing.jpg", 404, "Not Found", {}, None)
    monkeypatch.setattr(build.urllib.request, "urlopen", fail)
    monkeypatch.setattr(build.time, "sleep", lambda delay: sleeps.append(delay))

    try:
        build.fetch("https://example.test/missing.jpg", tmp_path / "image.jpg")
    except RuntimeError as exc:
        assert "permanent HTTP 404" in str(exc)
    else:
        raise AssertionError("404 should fail")
    assert sleeps == []


def test_fetch_retries_rate_limit_then_succeeds(tmp_path, monkeypatch):
    calls = []
    class Response:
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return False
        def read(self):
            return b"x" * 20_001

    def flaky(*args, **kwargs):
        calls.append(1)
        if len(calls) == 1:
            raise HTTPError("https://example.test/image.jpg", 429, "Too Many Requests", {}, None)
        return Response()

    monkeypatch.setattr(build.urllib.request, "urlopen", flaky)
    monkeypatch.setattr(build.time, "sleep", lambda delay: None)
    dest = tmp_path / "image.jpg"
    build.fetch("https://example.test/image.jpg", dest)
    assert len(calls) == 2
    assert dest.read_bytes() == b"x" * 20_001


def test_fetch_retries_transient_network_error(tmp_path, monkeypatch):
    calls = []
    class Response:
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return False
        def read(self):
            return b"y" * 20_001

    def flaky(*args, **kwargs):
        calls.append(1)
        if len(calls) == 1:
            raise URLError("temporary DNS failure")
        return Response()

    monkeypatch.setattr(build.urllib.request, "urlopen", flaky)
    monkeypatch.setattr(build.time, "sleep", lambda delay: None)
    dest = tmp_path / "image.jpg"
    build.fetch("https://example.test/image.jpg", dest)
    assert len(calls) == 2
    assert dest.read_bytes() == b"y" * 20_001
