# TOKEN_PLAN: same output, a fraction of the tokens

Chair seat, 2026-12-05. I worked from the owner's measured facts and did not browse. I checked the repo only briefly: `engine/stages/qc.py` already checks for dark pixels, but only on the brand end card, and `engine/providers/align.py` uses faster-whisper. No savings figure below has been measured yet. They are rough estimates, and step 0 is to measure them.

## Priorities (biggest saving first)

| # | Change | Est. saving |
|---|---|---|
| 1 | **Start a fresh session for each firing.** Stop sending all 5 daily firings into one long-lived session. Each run starts small: it reads `docs/council/RUN_BRIEF.md` (about 1 page), `engine queue` output, and the spec template. State belongs in the repo (queue, `state.py`), not in chat history. | 50-70% of total |
| 2 | **Fetch and extract sources with a script** (`scripts/fetch_sources.py`). It takes the URLs in a spec, fetches them with curl, strips each page to text, and saves `sources/<id>.txt` with a SHA and the date. The run and the reviewer read the cached extracts and do not fetch again. The model only picks which URLs to use. | 10-15% |
| 3 | **Find images with a script** (`scripts/find_images.py`). It searches Commons once with exponential backoff on 429. If that fails, it falls back to the NASA Image Library (PD). It filters to PD/CC0 licences only, caches results on disk, and checks mean luma so it rejects images that are too dark (below ~0.18) or blown out. It writes a contact sheet with the licence, URL and luma for each image. The model looks at **one** downscaled contact sheet, not every preview. | 10-15% (fewer turns lost to retries, fewer vision tokens) |
| 4 | **Use a cheaper reviewer with a narrower brief.** Keep the reviewer, because it catches real errors. Run it on Sonnet. It only gets the spec, the cached source extracts and the contact sheet. It checks three things: (a) every claim matches a quoted line from a source, (b) no overstatement, (c) each image matches its caption and licence. It fetches nothing. If it flags something it cannot decide, Opus or the owner looks at it. | about 70% of the 95k per review |
| 5 | **Make the lint stricter, with no LLM** (`engine/editorial_rules.py` plus a QC pre-flight). (a) Run the luma check on every still before rendering, not just the end card. That covers the 2 black-photo failures. (b) Lint decimals: any narration token that matches `\d+\.\d+` must be spoken as words before TTS ("one point three two"), and the aligned captions must be checked against the script text so Whisper output like "1.32" is caught. (c) Retry the ffmpeg step once automatically on a nonzero exit, which covers transient crashes. | removes re-render and debugging turns, ~5% |
| 6 | **Batch the runs.** Fire 2-3 times a day, writing 4-5 specs per firing, instead of 5 firings of 2 specs. Each firing pays the fixed cost of reading the brief and queue only once. Renders on Actions are already parallel (~28 min/video), so the daily output of ~10 videos stays the same. | 5-10% |
| 7 | **Match the model to the step.** Haiku handles queue triage and filling in package metadata. Sonnet writes the specs. Opus is used only for new formats or disputed reviews. | 20-40% on the remaining spend |

Combined estimate: **75-85% fewer tokens per video**. Most of that comes from #1 and #4.

## Rollout
0. Log tokens per run for 2 days to get a baseline. Without it, none of these percentages can be checked.
1. Do #1 and #6 first. They are configuration only and need no code.
2. Build scripts #2, #3 and #5 on a branch, each with a test in `tests/`. Media stays out of git and the caches go in `.gitignore`.
3. Switch the reviewer (#4) after a shadow week. Run Sonnet and the current reviewer side by side on 10 specs. Switch only if Sonnet's catch rate is at least 90% of the current reviewer's.

## Guardrails that stay unchanged
- Every factual claim cites a source in the spec, and the reviewer has to see a quoted line backing it.
- Images must be PD or CC0 only. The licence and URL are recorded for each image, and the script refuses anything else.
- The AI-voice/imagery disclosure goes into every post package. QC fails if it is missing.
- EUR 0. Haiku, Sonnet, Actions, Commons and NASA cost nothing extra under the current plan. Any paid API requires a costed proposal to the owner.

## Must stay human-approved (owner)
- All publishing. The owner posts manually, and posting is never automated.
- New formats or topics outside the approved slate, and any sensitive or health or news topic.
- Any spec the reviewer flagged that a later step overrode.
- Changes to guardrails, budget, the model tier for the reviewer, or the run schedule.
