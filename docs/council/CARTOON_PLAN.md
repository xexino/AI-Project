# CARTOON_PLAN: chair decision

## Decision
**Series:** "Small Repairs" with Bram Ollo (`CARTOON_CONCEPTS.md`).

**Order:**
1. "The Music Box".
2. "The Watched Kettle" (`CARTOON_TRENDS.md` pitch 1, recast as a kettle left at Bram's window).
3. "The Last Sock" (pitch 4: one sock left for darning, and its partner turns up the next morning).

**Why:**
- Half of the shots in a Bram episode contain no character, and the rest work as backs or silhouettes. That suits a free model that drifts on faces.
- Tuck appears in almost every shot.
- The music-box twist turns amusement into warmth, which gets shared (Trends findings 2 and 3).
- The loop is already written into the script.
- None of the three episodes needs a cited fact.

## Character bible: Bram Ollo
- **Look:** short, round, egg-shaped and bald, with **huge white bushy eyebrows**. That is the one feature that has to survive.
- **Colours:** mustard cardigan `#D9A441`, navy apron `#2E3F5C`.
- **Cut:** the loupe cord, screwdriver and patches.
- **World:** a repair window with teal shutters, an oak bench and a brass lamp.
- **Personality:** patient, dry, secretly sentimental.
- **Voice:** `bm_george`, speed 0.96.

**Rules:**
- One character per shot.
- No small objects in his hands.
- Notes are always blank paper. Their words appear only as caption titles.

**Tool facts (`tools/aigen/generate.py`):**
- The prompt is built as `shot prompt, style`.
- The default `lcm-ssd-1b` runs at guidance 1.0, so **the negative prompt is ignored**. Exclusions must be worded positively, for example "blank paper".
- CLIP truncates at 77 tokens, so keep CHAR, the scene and STYLE to 55 words or fewer.

**CHAR (prepend to shots marked B):**
`Bram, chubby bald old clay man, huge white bushy eyebrows, mustard cardigan, navy apron,`

**STYLE:**
`claymation stop-motion, plasticine with fingerprints, miniature handmade set, warm lamp light, soft bokeh`

**NEGATIVE:**
`photo, photorealistic, cgi, glossy, anime, text, letters, watermark, logo, extra fingers, deformed hands, beard, hair, multiple people, blurry`

**Seeds:** fix one seed per shot. For B shots, render three seeds and pick the most on-model.

## Episode 1: "The Music Box"
- **Length:** 170 words, about 66 s. The hook is 10 words, and line 25 runs into line 1.
- **Shot timing:** shots 13 and 19 run 3 s; the others run 2 to 2.8 s.

| # | Narration | Scene prompt | Cam | SFX |
|---|---|---|---|---|
| 1 | Someone leaves a broken thing at my window every morning. | dented teal tin music box on dewy windowsill, teal shutters, dawn | punch | shutter creak |
| 2 | Toasters. Kites. Once, a violin. | broken toaster, kite and violin piled on workbench | drift | clatter |
| 3 | Today, a music box. | B, from behind at workbench, lifting tin box toward lamp | push | tin rattle |
| 4 | The note said: "My nan's. Stopped when I was six." | folded blank cream note tied with red string to tin box | arc | rustle |
| 5 | I'm Bram. Forty years in this window. | B, wide, tiny figure in glowing window of crooked clay house, dawn | pullback | room tone |
| 6 | Music boxes are simple: a drum, some pins, a steel comb. | open music box, big brass cylinder, silver comb, macro | drift | tick |
| 7 | Wind it. Nothing. | big brass winding key on tin box, close-up | punch | dry click |
| 8 | So I opened her up. | B, over the shoulder, open tin box under brass lamp | push | squeak |
| 9 | Spring, fine. Pins, fine. | large coiled brass spring seen through round magnifying glass | arc | two ticks |
| 10 | But something was wedged under the comb. | corner of blank paper under silver comb, dramatic light | punch | low sting |
| 11 | Paper. Folded eight times. | thick folded paper square on oak bench, spotlight | drift | paper pull |
| 12 | A child's pencil. | cream paper with colourful crayon swirls on wood | push | whoosh |
| 13 | "Nan, I hid this so your song never stops." | B, side silhouette against warm lamp, paper held up | pullback | silence |
| 14 | Well. | B, close-up, deadpan, one eyebrow raised | arc | beat |
| 15 | It did the exact opposite. | folded paper jammed in silver comb, open music box | punch | comic boink |
| 16 | I laughed. Just a little. | B, from behind, round shoulders shaking, lamp glow | drift | soft chuckle |
| 17 | Then I cleaned the comb, one tooth at a time. | small paintbrush on silver comb, glowing dust, macro | push | brush ticks |
| 18 | A drop of oil. A quarter turn. | golden oil drop falling onto brass gear, macro | punch | drip, ratchet |
| 19 | And there it was. | open music box glowing gold, rising sparkles, dark workshop | pullback | original melody |
| 20 | I pressed the note flat and tucked it in the lid, where songs can't get stuck. | blank paper in red velvet box lid, soft glow | arc | melody |
| 21 | Next morning, the box was gone. | empty windowsill, teal shutters, morning mist | drift | birdsong |
| 22 | In its place: cake, and a new note. | cake slice on plate beside folded blank note, windowsill | push | plate clink |
| 23 | "It plays again. I'm six again. Thank you." | B, eating cake, crumbs in eyebrows | pullback | melody hum |
| 24 | I don't really fix things. I find what got stuck. | B, silhouette from behind at glowing window, dawn | drift | room tone |
| 25 | So tomorrow I'll open the shutters again, because... | teal shutters opening, new broken object on sill | punch | shutter creak, as in shot 1 |

**Captions:**
- Show the hook line on screen from 0 to 2 s.
- Lines 4, 13 and 23 appear as handwritten titles.

**Before posting:**
- The melody is ours.
- No brands.
- The owner posts the video and labels it as AI imagery and AI voice.

**Not verified:**
- How consistent Bram stays in SSD-1B.
- Git: this seat has no shell, so commit this file on a branch.
