"""List factory specs that still need a video (for the GitHub Actions matrix).
    python tools/factory/plan.py --done "<ids already on the videos branch>" [--only "id1 id2"] [--max 12]"""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from build import lint  # noqa: E402

ap = argparse.ArgumentParser(); ap.add_argument("--done", default=""); ap.add_argument("--only", default=""); ap.add_argument("--max", type=int, default=12)
a = ap.parse_args()
done, only = set(a.done.split()), set(a.only.split())
todo = []
for f in sorted(Path("factory/specs").glob("*.json")):
    spec = json.loads(f.read_text())
    if (only and spec["id"] not in only) or (not only and spec["id"] in done):
        continue
    errs = lint(spec)
    if errs:
        print(f"skip {spec['id']}: {errs}", file=sys.stderr); continue
    todo.append(spec["id"])
print(json.dumps(todo[: a.max]))
