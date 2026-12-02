# Council plan: chair synthesis (studio producer)

This plan merges the [engine roadmap](ENGINE_ROADMAP.md), the [content slate](CONTENT_SLATE.md) and the [go-viral plan](GO_VIRAL_PLAN.md), with the rulings from the [reality check](REALITY_CHECK.md). 🔒 marks items that need the owner.

## The bet
ODDLIGHT is **true things that feel impossible**: cited, calm, short science stories, plus a numbered cartoon side series. We grow by posting many honest, varied, well-hooked videos, measuring them, and doubling down on what holds viewers. We don't use bait, reposts or template spam; YouTube and TikTok both penalise those now.

## Done in this session
- 14 council agents are installed in `.claude/agents/` (see `docs/COUNCIL.md`).
- Engine:
  - a blank-frame guard;
  - an opt-in caption outline and shadow;
  - an opt-in luma floor on the delivery encode. Measured on 006, it does **not** remove the remaining specks, which are encoder ringing at text edges.

## Next 2 weeks
| When | Who | What |
|---|---|---|
| Days 1–2 | Engine | Re-run 006 captions, assembly and QC with `outline: 3` (the luma floor was measured and does not remove the text-edge ringing, see the reality check). Run the 48-frame PNG/JPEG/pipe benchmark. Add a disk check before rendering. |
| Days 2–3 | Edit | **006 cut-down (~55 s)** with the "2,000 years" hook first. **003 re-cut**, opening on the 10,935 m line. |
| Days 3–4 | Engine | Encode the picture lossily only once. Ducking at a set depth (−9 dB). `--preview` mode. |
| Days 3–5 | Story | Rewrite 005 without NASA/IKEA and fix the end card. Script slate #3 (vents) and #7 (8 minutes) after checking their facts at the source. |
| Day 5+ | Growth | Write `delivery/packaging.json` for each video (title, first-frame text, caption, pinned sources, AI disclosure). Add a posting-log template. |
| 🔒 Owner | You | Create the TikTok, YouTube and Instagram accounts by hand, turn the AI labels on, and upload the clean masters yourself on the [14-day schedule](GO_VIRAL_PLAN.md#2-launch-plan), with 001 Greenland shark first. |

## Launch order (after the rulings)
001 shark → 004 pigeon → 002 Tunguska → 003 (re-cut) → 006 (cut-down) → 005 (rewritten). Stop when a slot's video isn't ready; don't post filler.

## Decisions for the owner 🔒
1. **Where the videos live on GitHub.** This repository is public, and this session can't create Releases.
2. **Accounts and posting.** These are always manual and always yours.
3. **Brand-wide caption style.** Should the outlined captions become the default?
4. **AI upscaling** (Real-ESRGAN) of documentary photos: allowed? If so, with what disclosure?
5. **GPU budget** for a Blender/Cycles renderer, if wanted later. Until then everything stays at €0 on CPU.
6. **Recorded ambience:** may we use a Freesound account, or only public-domain NPS/NOAA recordings?
