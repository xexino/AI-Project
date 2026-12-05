# ODDLIGHT classic movies (series "ONE TAKE")

One JSON spec per edit in `factory/movies/`. Pushing one to `claude/tender-dirac-duack6` starts the
[`movies` workflow](../../.github/workflows/movies.yml): cut the clips (picture only), Kokoro narration, Whisper timing,
FFmpeg clip scenes (`builtin:clip`, engine/providers/clip.py), synth score, kinetic captions, QC, then the MP4 + sidecar
go to the `videos` branch under `movies/`. Nothing is posted anywhere.

## Legal guardrails (checked by `python tools/movies/build.py --check <spec>`)
- **US public domain only**: `film.year` < 1931 (published in the US before 1931), or `film.pd_basis` says
  "US government work". Record `pd_basis` (why) and `pd_checked` (https pages where the date/status was verified).
- **Source**: `film.source.url` (the file) and `film.source.page` on archive.org or loc.gov; note the item's licence field.
- **Picture only**: clips are cut with `-an` and rejected if they carry audio. Restorations often add copyrighted scores;
  we never use them. Our own synth score and AI narration replace the sound.
- **No logos or trademarks** in captions or packaging beyond the film's title (performers' names are fine as facts).
  Avoid frames whose main subject is a studio logo card or a modern restoration credit.
- **Credit** the film (`film.credit`) - it goes into the end card and the sidecar; the caption or pinned comment must name it.
- **Facts**: every line that states how something was filmed cites a `claim` with `sources` that were read (a museum,
  archive, festival or Library of Congress essay, a peer-reviewed or primary source). A line that only describes the action
  on screen is marked `"non_factual": true`. Hedge what the source hedges ("biographies put the cost at...").

## Spec shape
`id` (`m001-...`), `title`, `topic`, `series`, `voice`, `lang`, `speed`, `mood`, `framing` (`fit` = whole 4:3 frame over a
blurred fill, default; `fill` = 9:16 crop at `crop_x`), `film`, `packaging`, `sources`, `claims`, and 4-14 `shots`:
`{"text", "claims" | "non_factual", "clip": {"in": s, "out": s}, "camera": punch|push|drift|pullback|locked, "pop"?}`.
`in`/`out` are seconds in `film.source.url`; the narration of a shot must fit its clip (+1.5 s; the last frame holds).
90-190 words (45-75 s), hook <= 14 words, numbers in words, last line loops to the hook. Pops as in the factory README.

Pick timecodes with a contact sheet of the remote file (no full download), e.g. one frame every 3 s from 4000 s:
`for t in $(seq 4000 3 4090); do ffmpeg -ss $t -i "$URL" -frames:v 1 -vf scale=200:-1 f$t.png; done` then `tile`.
