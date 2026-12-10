# Quality backlog (from watching renders)

First watch: 2026-12-08, f044 pronghorn + f046 Venus (frames via `tools/factory/watch.sh`, judged by the short-video-editor seat).

- [x] Hook box scaled in from 40% so frame 0 (the thumbnail) showed an unreadable sliver -> now full size from frame 0 (engine/stages/captions.py).
- [ ] Videos too long (46-54 s for one fact): target 25-35 s, 70-95 words (RUN_BRIEF updated; enforce in build.py --check).
- [ ] Hook line too long (14 words): <= 8 words, payoff first (RUN_BRIEF updated).
- [ ] Stills hold 5+ s and repeat: about 3 s per image, no repeats before the loop shot.
- [ ] Per-word captions vary in size and sit over busy images or the subject: one size >= 64 px with outline/pill, lower-middle safe area.
- [ ] Image QC: reject multi-panel/composite pictures (f046 frame 0 showed two half-planets split by a white bar), soft upscales, and crops that cut the subject (headless/legs-only pronghorn).
- [x] End card nearly black, 'oddlight' unreadable -> root cause: 1.6 s card with timings built for 3+ s (wordmark finished fading in as the fade-out began). Timings now scale with card length (engine/three/builtin/endcard.js, 2026-12-10).
- [x] Pop sub-labels too small -> KBigSub 76 -> 96 px (2026-12-09).
- Can't be judged from stills: motion, audio sync, voice quality. Loudness OK (-14.3 to -14.7 LUFS).

Second watch: 2026-12-09, f042 Olympus Mons, f043 Glacier Bay, f045 bison (rendered before the frame-0 hook fix).
- [x] (2026-12-09, partial) image gate in find_images --check: `flags` = dark, washed (luma > 225), black-border, panel-split; catches the f046 two-panel Venus image. Not caught yet: diagonal black wedges on orbiter strips, screenshots, tiny subjects. Original item: automatic image gate in `build.py --check` / find_images: reject stills with >8% pure-black border columns (raw orbiter strips, f042), mean luma > 225 (washed-out), UI/map screenshots (f043 NPS web map), and subjects too small to read (f045 bison specks in haze).
- [ ] Opening frame must show the subject clearly (f043 blurred ice, f045 distant specks).
- [ ] Label off-topic comparison images on screen (f042 Earth/Everest image reads as Mars).
- [ ] Avoid anachronistic pictures against historical lines (f043 modern tour boat under the 1790s Vancouver line).

Third watch: 2026-12-09, f047 Great Sand Dunes (35.7 s) and f048 Craters of the Moon (40.9 s), first renders with the fixes.
- Confirmed: hook full-size and readable at frame 0; per-word captions consistent and outlined. Pop sub-labels not caught by the 2.5 s sampling.
- [ ] Still ~5 s per image with 8 shots: use 10-12 shots per 70-95-word script (RUN_BRIEF updated).
- [ ] f048 pacing slow (2.3 words/s) plus long loop tail and end card: shorten the tail/end card.
- [x] Colour grade solarises some photos -> kinetic grade toned down to contrast 1.04 / saturation 1.06 (was 1.07 / 1.14), tools/factory/build.py, 2026-12-10.
- [ ] Loop shot needs a visible subject (f048 ended on white sky); washed Moon photo (AS14-64-9099) and false-colour satellite map read as blank/UI.
- [x] End card still near-black (fixed 2026-12-10, see above).

Fourth watch: 2026-12-10, f049 magnetic pole (43.6 s).
- Historic maps and portrait read well on phone; de Jode loop map has a clear subject.
- [x] Per-word caption size 'varies': not a bug; each chunk pops in from 55% scale for 90 ms and a still can catch it mid-pop.
- [ ] Captions land on the subject (compass dial, hands): move the caption band when the subject is lower-middle, or pick images with clear lower thirds.
- [ ] Generic stand-in images (blue ocean ISS frame under '55 km a year', brass compass for 'phone compass apps'): prefer on-topic images or say less.
- [ ] Check the transition at about 2.5 s (map over portrait looked like a split layout).

Fifth watch: 2026-12-10, f050 Ganymede (35.5 s), f051 Saturn hexagon (40.1 s).
- Confirmed: end card now shows the wordmark and tagline (tagline a little dim).
- [x] Near-blank beige/white frames (f051 opening PIA21611, ~12.5 s) -> new `flat` flag (luma std dev < 18) in find_images --check.
- [ ] Thin vertical seam line in f051's hook frame: add a seam check (full-height dark/bright column) to the gate.
- [ ] Off-topic CGI/data maps under key claims (f050 magnetic-field CGI, Galileo map screenshot under 'MORE WATER'): prefer photos; label graphics on screen.
