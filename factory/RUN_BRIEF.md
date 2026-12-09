# Factory run brief (read this first; nothing else is needed to start)

Goal (owner, 2026-12-08): QUALITY OVER VOLUME. Each run adds only N = 2-3 specs, and first WATCHES the last renders and
improves the shared template/engine. GitHub Actions renders for free (prep -> render shards -> finish -> `videos` branch).

## Steps
1. Setup: `git fetch origin claude/tender-dirac-duack6 && git checkout -B claude/tender-dirac-duack6 origin/claude/tender-dirac-duack6`.
2. Renders: `gh api "repos/xexino/AI-Project/actions/runs?branch=claude/tender-dirac-duack6&per_page=3" --jq '.workflow_runs[]|select(.name=="factory")|"\(.id) \(.conclusion)"'`.
   If the latest failed: list jobs with `conclusion!="success"`, read only the failed job's log lines matching `stage_failed|QC|FAIL`.
   Known fixes: black segment -> swap a dark photo (use `--check`, keep dark < 60); unaligned words -> numbers in words, no
   two-digit decimals; ffmpeg crash (rc=-11) -> `gh api -X POST repos/xexino/AI-Project/actions/runs/<id>/rerun-failed-jobs` once.
3. Topics: next unchecked lines of `factory/QUEUE.md` (skip ones marked thin). If fewer than 4 remain, append 10 new
   "true things that feel impossible" topics documented by NPS/USGS/NASA/NOAA/USFS/Smithsonian.
4. Facts: fetch the primary page with curl (browser User-Agent) and grep the exact sentences; cite only what you read.
   One WebSearch per topic at most, to find the right primary page.
5. Images: `python3 tools/factory/find_images.py "<query>" --check` (skip any hit whose `flags` is not empty) (Commons, falls back to NASA on 429; `--source nasa` for space).
   Use the description to match each line; skip `dark` > 60. Don't view previews unless a description is empty.
6. Spec: copy the shape of the newest spec in `factory/specs/` (kinetic style, 2 `pop`s, packaging with AI disclosure).
   SHORT: 25-35 s = 70-95 words, 10-12 shots (about 3 s per image; 8 shots still held about 5 s each in f047/f048), hook <= 8 words that states the payoff, numbers in words,
   no 'percent', 'minus' or decimals (Whisper writes digits), last line loops to the hook. `first_frame_text` <= 8 words.
   Images: the opening image must be sharp, full-frame and the most striking one; no multi-panel/composite pictures, no image
   used twice before the final loop shot. `python3 tools/factory/build.py --check <spec>` until ok.
7. Watch + review (ONE sonnet subagent, `oddlight-short-video-editor`): first run
   `tools/factory/watch.sh <scratchpad>/watch <ids of the 2-3 newest rendered specs>` and have it Read the hook_*.jpg, sheet_*.jpg
   and end.jpg frames as a scrolling viewer: stop-scroll at 0-1.5 s, readability at phone size, retention drop points, and
   the top template/engine fixes. Same subagent also reality-checks the new specs against their sources (required fixes only,
   under 300 words). Apply the spec fixes, and make ONE engine/template improvement per run from its list (small, safe,
   syntax-checked), noted in LOG.md. Open engine issues live in `factory/QUALITY.md`; tick them when fixed.
8. Close: tick the topics in QUEUE.md (`-> f0NN`), add one line to `factory/LOG.md`, commit (message ends with the two
   attribution lines from the scheduled prompt), push with retry; on rejection fetch + merge FETCH_HEAD, then push.

## Rules
EUR 0. Never post anywhere. No credentials. Every fact cited; PD/CC0 images only, credited; AI narration disclosed. No bait.
No media in git. Push only to `claude/tender-dirac-duack6`; never main/videos; no force-push.
End with 3 lines: specs added, fixes, anything blocked.
