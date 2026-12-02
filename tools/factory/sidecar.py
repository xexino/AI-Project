"""Posting sidecar for a factory video: title, caption, hashtags, sources, AI disclosure, QC result (manual posting only)."""
import json, sys
from pathlib import Path
pid = sys.argv[1]; d = Path("productions") / pid
p = json.loads((d / "project.json").read_text()); spec = json.loads(Path(f"factory/specs/{pid}.json").read_text())
qc = {}
for f in (d / "work/qc/qc_report.json",):
    if f.exists():
        r = json.loads(f.read_text()); ch = r.get("checks", []); qc = f"{sum(c['pass'] for c in ch)}/{len(ch)}"
import subprocess
dur = None
try:
    dur = round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                      str(d / "delivery/final_video.mp4")], capture_output=True, text=True).stdout), 1)
except Exception:
    pass
print(json.dumps({"id": pid, "title": p["title"], "series": p.get("series"), "duration_s": dur, "qc": qc,
                  "packaging": spec.get("packaging", {}), "ai_disclosure": "AI narration voice (Kokoro). Public-domain photographs, depth-animated: not original footage.",
                  "image_credits": sorted({s["image"]["credit"] for s in spec["shots"]}),
                  "sources": [{"citation": s["citation"], "url": s.get("url") or s.get("doi")} for s in p["sources"]],
                  "claims": [{"text": c["text"], "sources": c["sources"]} for c in p["claims"]]}, indent=1, ensure_ascii=False))
