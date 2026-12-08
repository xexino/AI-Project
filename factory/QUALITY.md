# Quality backlog (from watching renders)

First watch: 2026-12-08, f044 pronghorn + f046 Venus (frames via `tools/factory/watch.sh`, judged by the short-video-editor seat).

- [x] Hook box scaled in from 40% so frame 0 (the thumbnail) showed an unreadable sliver -> now full size from frame 0 (engine/stages/captions.py).
- [ ] Videos too long (46-54 s for one fact): target 25-35 s, 70-95 words (RUN_BRIEF updated; enforce in build.py --check).
- [ ] Hook line too long (14 words): <= 8 words, payoff first (RUN_BRIEF updated).
- [ ] Stills hold 5+ s and repeat: about 3 s per image, no repeats before the loop shot.
- [ ] Per-word captions vary in size and sit over busy images or the subject: one size >= 64 px with outline/pill, lower-middle safe area.
- [ ] Image QC: reject multi-panel/composite pictures (f046 frame 0 showed two half-planets split by a white bar), soft upscales, and crops that cut the subject (headless/legs-only pronghorn).
- [ ] End card nearly black, 'oddlight' unreadable: make it high-contrast for >= 2 s or drop it.
- [ ] Pop sub-labels too small.
- Can't be judged from stills: motion, audio sync, voice quality. Loudness OK (-14.3 to -14.7 LUFS).
