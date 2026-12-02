# ODDLIGHT factory

One JSON spec per video in `factory/specs/`. Pushing a spec to `claude/tender-dirac-duack6` starts the
[`factory` workflow](../.github/workflows/factory.yml). On free GitHub-hosted runners it:
1. fetches the public-domain photos;
2. computes depth maps (Depth-Anything-V2-Small);
3. runs the full engine (Kokoro narration, Whisper timing, stills-2.5D render, synth score, captions, assembly, QC);
4. commits each QC-passed MP4 with a posting sidecar to the `videos` branch under `factory/`.

Nothing is ever posted to a social platform.

## Spec rules (checked by `python tools/factory/build.py --check <spec>`)
- `id` looks like `f007-topic`. Use 4–14 shots and 60–330 narration words; 45–60 s (≈110–150 words) is the target.
- Every shot has:
  - narration `text`;
  - the `claims` it states;
  - an `image` with `commons` (file name) or `url`, plus `license` (public domain or CC0 only), `credit` and `page`.
- Every claim cites `sources` (https URL or DOI) that were actually read. Write numbers out in words ("nineteen eighty").
- Hook ≤ 14 words in shot 1; the last line echoes the hook (loop).
- Find images with `python tools/factory/find_images.py "query"`. It prints only PD/CC0 files.
- `packaging`: `first_frame_text`, `caption`, `hashtags`, `pinned_comment` (sources and AI disclosure). The owner posts by hand.

Example: [`specs/f001-st-helens.json`](specs/f001-st-helens.json).
