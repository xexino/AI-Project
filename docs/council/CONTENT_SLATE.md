# Content slate: story and edit panel

Seats: producer, visual storyteller, content creator, short-video editor. **We have not watched any video.** Every judgement below comes from the `project.json` scripts, the QC reports and the repo's own review notes.

## 1. Positioning and lead video

**ODDLIGHT: true things that feel impossible.** Short, calm, cited stories about deep time, deep sea and deep space, built from public-domain photographs and procedural 3D, with a dry cartoon side channel for comedy.

**Lead with 001 Greenland shark** (53.7 s, QC 24/24, −14.3 LUFS):
- Strongest hook in the repo ("a shark … probably older than the United States"), then one fact revealed in layers, from a single source (Nielsen et al., *Science*, 2016).
- **Runner-up: 006 Deep coral** (photoreal NOAA stills, QC 25/25). At 119.5 s it is too long, the payoff ("2,000 years") waits until s08, and captions are weak on pale shots. Recut it to about 55 s with the coral's age as the hook.
- **Not 005:** its last run **failed QC** (frozen video > 0.6 s), and its jokes depend on two real brands, so it needs a rewrite. 004 (26 s, QC 25/25) is a usable comedy test.

## 2. Series formats

### A. STILL HERE (deep-time stills)
- **Length:** 45–60 s, 7–9 shots.
- **Beats:**
  1. Hook (0–2.5 s): the impossible claim, stated flat.
  2. Name and place (2.5–8 s).
  3. "How do we know?" (the method).
  4. The number, on screen once.
  5. A second surprise.
  6. The stakes or a human-scale comparison.
  7. A closing line that echoes the hook.
- **Hook rules:** the first frame already shows the subject. Speech starts at ≤ 0.3 s, and the hook is ≤ 14 words and ≤ 2.5 s. No logo or title card before the hook.
- **Signature:** the LOOK_V1 stills-2.5D grade, voice `bm_george`, some locked-off shots, no score for the first 15 s, and one "number" title per episode (phrase-once).
- **Why it costs €0:** public-domain images (NOAA, NASA, USGS, NPS, USFS), local depth model, local Kokoro voice, CPU render. This exact pipeline delivered 006.

### B. IMPOSSIBLE NUMBERS (procedural 3D)
- **Length:** 30–45 s.
- **Beats:**
  1. Hook: one number.
  2. A familiar reference object.
  3. Scale it up in two steps.
  4. The punch comparison.
  5. A one-line caveat (for example "average distance" or "nonstop, no sleep").
  6. A loop back to the hook.
- **Hook rules:** the number is on screen in frame 1 and spoken by 1.5 s.
- **Signature:** one continuous camera (003's `uses_timeline`), a graphic diagram style (procedural 3D reads as stylised, so lean into it), and a counter that ticks up with a click.
- **Why it costs €0:** three.js scenes like 002/003 (003 rendered end to end in about 9 min on 4 vCPU), no external assets, one sourced calculation per episode.

### C. THE DESK (two-character comedy)
- **Length:** 25–40 s, 6–10 lines.
- **Beats:** an absurd premise in line 1 → a straight-man question → escalation × 2 → reversal → button line, then a silent reaction hold.
- **Hook rules:** the funniest premise is spoken in the first line, with both characters in frame from frame 1.
- **Signature:** the same original cel-shaded characters and desk set (reuse from 005), with `am_puck` plus one other Kokoro voice.
- **Constraints:** no lip sync, so mouths are hidden or the speaker does a squash-and-stretch "talk bob"; the listener keeps idle motion, or the frozen-video check fails as on 005.
- **Why it costs €0:** one set, two local voices, short renders.

## 3. Slate (12 episodes)

Check every claim against the named source before scripting; "check" marks figures not verified here.

| # | Series | Title | Premise | Hook line | Images / render | Carrying fact or joke (source to check) |
|---|---|---|---|---|---|---|
| 1 | A | The Trees Older Than the Pyramids | Bristlecone pines in Nevada | "This tree was already old when the pyramids went up." | NPS Great Basin photos (public domain) | Great Basin bristlecones exceed 4,000 years; the oldest known is about 4,800 (NPS Great Basin; check exact figure) |
| 2 | A | The Forest That Is One Tree | Pando, Utah | "This whole forest is one living thing." | USDA Forest Service, Fishlake NF photos | About 47,000 stems sharing one root system (USFS; check). Avoid age claims, which are disputed |
| 3 | A | Life Without Sunlight | Hydrothermal vents, 1977 | "In 1977, scientists found life that doesn't need the sun." | NOAA Ocean Exploration ROV stills | Vent ecosystems run on chemosynthesis, discovered at the Galápagos Rift in 1977 (NOAA, WHOI) |
| 4 | A | The Mountain That Fell Sideways | Mount St. Helens, 1980 | "In 1980, a mountain's whole north side slid away in seconds." | USGS photos (public domain) | The largest landslide in recorded history (USGS Cascades Volcano Observatory) |
| 5 | A | Rainbow Made of Microbes | Grand Prismatic Spring | "These colours aren't minerals. They're alive." | NPS Yellowstone photos | The colour bands are microbial mats sorted by water temperature (NPS Yellowstone) |
| 6 | A | Less Than a Pixel | The Pale Blue Dot, 1990 | "Every person who ever lived is in this dot." | NASA/JPL image (public domain) | Voyager 1 photographed Earth from about 6 billion km; Earth fills less than one pixel (NASA/JPL; check pixel figure) |
| 7 | B | 8 Minutes of Not Knowing | If the Sun vanished | "If the Sun disappeared, you wouldn't know for eight minutes." | Procedural Sun, Earth and a light front | Sunlight takes about 8 min 20 s (≈ 499 s) to reach Earth (NASA) |
| 8 | B | Walking to the Moon | Nonstop at 5 km/h | "Walk to the Moon without stopping. It takes nine years." | Procedural road, Earth and Moon | 384,400 km average ÷ 5 km/h ≈ 76,900 h ≈ 8.8 years (NASA Moon fact sheet) |
| 9 | B | Everest Would Drown | Everest dropped into Challenger Deep | "Drop Everest here and it vanishes." | Reuse the 003 trench section | 8,849 m (2020 survey) vs about 10,935 m depth: the summit ends up about 2 km under water (003 RESEARCH.md; Nepal/China 2020 survey) |
| 10 | C | Performance Review | The Pigeon CEO reviews an intern | "Your performance this quarter: you ate one crumb." | The 004 pigeon plus a new sparrow | Joke: "I'm promoting you to… the other bench." |
| 11 | C | Gravity Helpdesk | A caller complains about gravity | "Hi, I'd like to cancel gravity." | Desk set; the caller hangs upside down | Joke: "We can't refund it. You'd only fall for it again." |
| 12 | C | The Lighthouse Interview | A 005-style interview, rewritten without brands | "Can you work completely alone?" | 005 characters and desk | Joke: "I've been alone at every party since 2009." |

## 4. Editing rules the engine should enforce

- **Hook:** speech starts at ≤ 0.3 s (003's came at 0.60 s); hook ≤ 2.5 s and ≤ 14 words; frame 1 is never black, a logo or a title; first visual change by 2.0 s.

- **Cadence:** over 62 s needs owner sign-off. Documentary gets a new shot or reframe at least every 4 s (006's 6–13 s holds are long-form pacing); comedy reframes on every speaker change. QC's 0.6 s frozen-video limit stays, and no two consecutive shots share a length or move direction.

- **Captions:** 1–2 lines, ≤ 24 characters per line, 2–3-word chunks, 120 ms fades; at least 56 px with a shadow or 20 % box (006's 48 px failed on pale shots). Keep text out of the bottom 420 px, top 200 px and right 140 px (our estimate, not checked against platform specs). Phrase-once stays on; numbers show as digits.

- **Sound:** −14 LUFS ±1, true peak ≤ −1.5 dBTP; for the first 1.5 s only the voice plus at most one designed hit, with no music.

- **Loop and end card:** the last line returns to the hook's image or words (as 001 does), with the last narrated frame matching frame 1's composition. End card ≤ 1.5 s (006's was 2.4 s) with series name, "Sources in description" and the AI-voice disclosure (Kokoro is an AI voice, so it always applies). No "part 2" teases unless part 2 exists.

- **Export:** 1080×1920, 24 fps, H.264 High, yuv420p, AAC 48 kHz; luma floor Y ≥ 18 on grained stills.

**Not verified here:** platform retention benchmarks, current UI safe zones, and the figures marked "check" above.
