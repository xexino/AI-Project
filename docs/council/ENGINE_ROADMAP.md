# Engine roadmap (Engine & Look panel)

Seats: technical artist, AI engineer, Blender engineer, audio engineer. Written 2026-12-02 from the code on `council/oddlight-agents`. No code was changed and nothing was rendered for this document. *(est.)* marks numbers that were not measured.

## 1. Diagnosis

1. **Frame I/O is heavy.** `engine/three/index.html` returns each frame as `toDataURL('image/png')`, and `render.mjs` base64-decodes and writes it. Shader grain (`engine/three/lib/stills.js`, `LOOK_V1.grain`) makes each frame about 4.2 MB, so a 120 s film is about 12 GB. Free disk today is 5.4 GB.
2. **Bad frames pass.** `engine/stages/visuals.py` only counts frames. The 48 KB blank frames from the disk-full incident were caught later, by QC (006 `REVIEW.md`).
3. **Three lossy encodes.** `engine/stages/assemble.py` encodes clips at CRF 12, the master at CRF 18 (`slow`) and the delivery at CRF 23. This damages grain and creates below-black specks. The cause of the ~20 min assembly time is not profiled.
4. **Weak captions.** In 006, `box_alpha` is 0 with shadow 0, so 48 px text has no box, outline or shadow and vanishes on pale shots. `qc.py` checks size and margins, not contrast.
5. **Lip flap, not lip sync.** `talk()` in `productions/005-worst-job-interview/scenes/interview.js` uses `|sin(17t)|` per word.
6. **Synthetic sound.** Beds are filtered noise (`engine/stages/audio.py`). Ducking is a generic `sidechaincompress` with no target depth; 006 wanted −9 dB.
7. **Soft stills.** Sources are 1280 px on the short edge, enlarged about 1.5×, with no sharpening. Depth uses Depth-Anything-V2-**Small**. It is the only Apache-2.0 size (Base and Large are CC-BY-NC), so it cannot simply be swapped for a bigger model.
8. **No GPU.** SwiftShader runs at about 1.2 frames/s on 4 processes. Path tracing on 4 vCPU is not viable for full films.

## 2. Ranked upgrades

Effort is in hours. Money is EUR 0 unless marked.

| # | Upgrade | Change | Viewer benefit | Effort | Compute | Money | Risk |
|---|---|---|---|---|---|---|---|
| 1 | **Frame-validity guard + disk preflight** | `visuals.py`: re-render frames under 25% of the scene's median size or with near-zero variance. Refuse a render that won't fit on disk. `render.mjs` stops on a failed write | No blank flashes, no wasted re-assemblies | 2–3 | ~0 | 0 | Low; end card needs an opt-out |
| 2 | **Captions v2** | `captions.py`: `outline`, `shadow`, default `box_alpha` 0.35, size 56–64, word "pop" for cartoons, right margin clear of platform buttons. `qc.py`: contrast check behind captions | Every word readable on a phone | 4 | ~0 | 0 | Low; edit panel signs off the style |
| 3 | **Cheaper frame I/O** | A: JPEG q95 or WebP from `index.html` (Chrome WebP losslessness **unverified**). B: pipe RGBA from `render.mjs` into FFmpeg (FFV1 or `-qp 0`) in 48-frame chunks so resume still works | More look passes per day; no disk-full failures | A 3, B 8 | A: −20 to −40% time, −70% disk *(est.)*; B: no frame files | 0 | A: JPEG blocking on grain; B: resume logic changes |
| 4 | **One lossy generation + luma floor** | `assemble.py`: lossless clips, master `medium`, opt-in `lutyuv` floor Y ≥ 18 | Cleaner grain and shadows; no sub-black specks | 3 | Assembly −30% *(est.)* | 0 | Low; compare against the 006 master |
| 5 | **Ducking with a set depth** | `sound.duck_db` (−9), as a numpy gain envelope from the VO WAVs; QC reports measured depth | Voice always clear; no pumping | 4 | ~0 | 0 | Low |
| 6 | **Lip sync: Rhubarb (MIT)** | New `visemes` step after narration, writing `work/vo/<id>.visemes.json`; scenes opt in with `uses_visemes`; 005 rig gets mouth shapes A–F plus X | Cartoon characters actually say the words | 8 | Seconds per line *(est.)* | 0 (pinned release binary) | Medium: untested on Kokoro audio |
| 7 | **Sharper stills** | Fetch originals (3888×2592). Lanczos pre-scale in `tools/stills/`. Contrast-adaptive sharpen in the `stills.js` look pass. Optional Real-ESRGAN (BSD-3) for non-evidentiary shots only | Crisp detail next to phone footage | 4 (+4 ESRGAN) | +3% *(est.)*; ESRGAN minutes per image on CPU *(unverified)* | 0 | ESRGAN invents texture: needs a policy |
| 8 | **Recorded ambience** | `audio.py` `"file"` bed/cue preset with loop crossfade; licences tracked via `package.licensing_problems`. Public-domain sources (NPS Natural Sounds, NOAA hydrophone), checked per file | Places sound real; removes the hiss tell | 6 + sourcing | ~0 | 0 | Medium: licence per file; media stays out of git |
| 9 | **Preview mode** | `--preview`: 540×960, 1 subframe, no grain, watermarked; `package.py` refuses it | Edit and motion judged 4–6× sooner *(est.)* | 3 | −75% for previews | 0 | Low |
| 10 | **Parallax without stretching** | `stills.js`: fade triangles across depth edges; auto `relief` from depth variance (0.06 for flat shots) | Moves look like camera moves, not warping | 6 | ~0 | 0 | Medium: holes at the edges |
| 11 | **Voice polish** | VO chain: de-esser, +2 dB at 3–5 kHz, one shared short room per film; per-character EQ for 005 (`am_puck`, `bm_george`) | Less "dry TTS"; two voices share one room | 3 | ~0 | 0 | Low; A/B by ear |
| 12 | **`renderer: blender`** (Cycles + OIDN) | New provider in `engine/providers/render.py` with the same frame contract; output goes through guard #1 | Real GI, volumetrics, caustics on hero shots | 30–40 | 1–3 min per frame on 4 vCPU *(est.)*, so days per film. **Needs a GPU** | **GPU: not EUR 0** | High |

## 3. First sprint (1–2 days)

1. **Day 1:** #1 with tests (truncated and blank PNG fixtures, mock renderer). Then #2. Re-run captions, assembly and QC on 006 (~20 min; no re-render).
2. **Day 1 late:** a 48-frame benchmark of one 006 shot: PNG vs JPEG q95 vs RGBA pipe, recording seconds and MB per frame in `LOOK.md`. Build #3 only after that.
3. **Day 2:** #4, checked against the current 006 master, then #5.
4. **Stretch:** run Rhubarb on two 005 lines before committing to #6.

Not verified: every *(est.)* figure, Chrome WebP losslessness, Rhubarb accuracy on Kokoro output, Real-ESRGAN CPU time, and where assembly time goes.

## 4. Needs owner approval

- **A GPU for #12:** a costed rental or hardware proposal before more than a design spike.
- **A Freesound (or other account-gated) library:** the council may not create accounts.
- **AI upscaling of documentary photos (#7):** whether it is allowed, and how it is disclosed.
- **A brand-wide caption-style change (#2):** it changes every past production when re-rendered.
