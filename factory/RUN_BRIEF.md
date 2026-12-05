# Factory run brief (read this first; nothing else is needed to start)

Goal: add N cited video specs per run (N in the scheduled prompt), pushed to `claude/tender-dirac-duack6`. GitHub Actions renders
them for free (prep -> 8 parallel render shards -> finish -> `videos` branch). Be lean: no browsing beyond what a spec needs.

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
5. Images: `python3 tools/factory/find_images.py "<query>" --check` (Commons, falls back to NASA on 429; `--source nasa` for space).
   Use the description to match each line; skip `dark` > 60. Don't view previews unless a description is empty.
6. Spec: copy the shape of the newest spec in `factory/specs/` (kinetic style, 2-3 `pop`s, packaging with AI disclosure).
   7-9 shots, 110-145 words, hook <= 14 words, numbers in words, last line loops to the hook.
   `python3 tools/factory/build.py --check <spec>` until ok.
7. Review: ONE subagent (model: sonnet) acting as `.claude/agents/oddlight-reality-checker.md`, given the spec paths, the source
   URLs and the image descriptions you used; under 250 words; required fixes only. Apply them.
8. Close: tick the topics in QUEUE.md (`-> f0NN`), add one line to `factory/LOG.md`, commit (message ends with the two
   attribution lines from the scheduled prompt), push with retry; on rejection fetch + merge FETCH_HEAD, then push.

## Rules
EUR 0. Never post anywhere. No credentials. Every fact cited; PD/CC0 images only, credited; AI narration disclosed. No bait.
No media in git. Push only to `claude/tender-dirac-duack6`; never main/videos; no force-push.
End with 3 lines: specs added, fixes, anything blocked.
