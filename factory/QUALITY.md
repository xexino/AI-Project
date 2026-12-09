# Quality backlog (from watching renders)

First watch: 2026-12-08, f044 pronghorn + f046 Venus (frames via `tools/factory/watch.sh`, judged by the short-video-editor seat).

- [x] Hook box scaled in from 40% so frame 0 (the thumbnail) showed an unreadable sliver -> now full size from frame 0 (engine/stages/captions.py).
- [ ] Videos too long (46-54 s for one fact): target 25-35 s, 70-95 words (RUN_BRIEF updated; enforce in build.py --check).
- [ ] Hook line too long (14 words): <= 8 words, payoff first (RUN_BRIEF updated).
- [ ] Stills hold 5+ s and repeat: about 3 s per image, no repeats before the loop shot.
- [ ] Per-word captions vary in size and sit over busy images or the subject: one size >= 64 px with outline/pill, lower-middle safe area.
- [ ] Image QC: reject multi-panel/composite pictures (f046 frame 0 showed two half-planets split by a white bar), soft upscales, and crops that cut the subject (headless/legs-only pronghorn).
- [ ] End card nearly black, 'oddlight' unreadable: make it high-contrast for >= 2 s or drop it.
- [x] Pop sub-labels too small -> KBigSub 76 -> 96 px (2026-12-09).
- Can't be judged from stills: motion, audio sync, voice quality. Loudness OK (-14.3 to -14.7 LUFS).

Second watch: 2026-12-09, f042 Olympus Mons, f043 Glacier Bay, f045 bison (rendered before the frame-0 hook fix).
- [ ] NEXT ENGINE FIX: automatic image gate in `build.py --check` / find_images: reject stills with >8% pure-black border columns (raw orbiter strips, f042), mean luma > 225 (washed-out), UI/map screenshots (f043 NPS web map), and subjects too small to read (f045 bison specks in haze).
- [ ] Opening frame must show the subject clearly (f043 blurred ice, f045 distant specks).
- [ ] Label off-topic comparison images on screen (f042 Earth/Everest image reads as Mars).
- [ ] Avoid anachronistic pictures against historical lines (f043 modern tour boat under the 1790s Vancouver line).
