# Reality check (veto seat)

This review covers `ENGINE_ROADMAP.md`, `CONTENT_SLATE.md` and `GO_VIRAL_PLAN.md` on 2026-12-02. It was checked against the repository, not against the panels' own summaries.

## Verdict
**APPROVED WITH CONDITIONS.** The plans are honest about what they don't know and spend nothing. Four contradictions between the panels and five unsupported claims have to be settled before anything is posted.

## Contradictions between panels (the chair must resolve)
| # | Conflict | Ruling |
|---|---|---|
| 1 | Growth posts **006 at 119.5 s** on day 11. The slate says cut it to about 55 s first. | Cut it first. Shorts accepts 3 minutes, but the payoff arrives about 70 s in. |
| 2 | Growth posts **005** on day 7. The slate says its jokes rely on two real brands, NASA and IKEA (`project.json` lines 97, 249, 374), and its QC was 24/25 (frozen end card). | **Hold 005.** Rewrite it without brands (slate #12), fix the end card, then post. In the meantime, 004 fills the comedy slot. |
| 3 | The roadmap wants caption *defaults* changed for every production. The slate wants ≥56 px with a box. | Change it per production (opt-in `outline`, already shipped). Changing the default for the whole brand needs the owner. |
| 4 | The slate wants a new picture **at least every 4 s**. 006 holds shots for 6–13 s. | Apply this to the cut-down short only; long cuts keep their pacing. |

## Claims that are not supported (must not ship as fact)
- **Everest in 003 ("8,849 m < 10,935 m"):** neither claim is in 003's research or `project.json`. Add the 2020 Nepal/China survey with a citation before it goes into any caption.
- **Slate figures marked "check":** bristlecone age, Pando's stem count, Voyager's "less than a pixel". None may be scripted until they are checked at a primary source.
- **Platform numbers:** the YPP 2027 thresholds, the TikTok Creator Rewards terms (only from third-party sources), Meta's AI-audio rule (only from a search snippet), posting at 17:00 UTC, and the UI safe zones. All are working assumptions, and none should be quoted as policy.
- **Speed-ups marked *(est.)* in the roadmap:** run the 48-frame benchmark before building anything on them.
- **"Make more like this" thresholds:** these are invented. The plan says so, and it recalibrates after 10 posts.

## Checked and true
- The engine quick wins are in the code and tested: the frame guard, the caption `outline`/`shadow` option and the `grade.floor` setting (74 tests pass). The roadmap's item 1 is only **partly** done. The guard re-renders below 10 % of the median frame size; it does not yet do the 25 % or variance check, and there is no disk check before rendering.
- 001, 003, 004 and 006 have QC reports with every check passing, and 002 delivered. Every science production cites its claims.
- Depth-Anything-V2 Base and Large are CC-BY-NC, so only the Small model is safe to use commercially.
- The growth plan doesn't automate posting, use logins or buy engagement, which keeps it inside the charter.

## Luma floor: measured, did not fix the specks
The 006 master was re-encoded with `lutyuv=y='max(val,20)'`, the same filter as `grade.floor: 20`.
- **Frames below video black (Y < 16):** 45 of 2,869 before, and still 45 after.
- **The minimum per frame** barely moves, because the remaining specks are x264 ringing around sharp burned-in text: the expedition label, captions and the end-card credits. They are not dark pixels in the source, so a floor applied before encoding can't remove them.
- The specks occur on 1.6 % of frames, a few pixels each. Not visible on a phone.

The `grade.floor` option stays opt-in and harmless, but it is **not** the fix. Candidate fixes are an outline or shadow behind text (both stay above black) or a lower CRF on text-heavy shots. 006's REVIEW also overstated the problem: its "every frame" claim is wrong.

## Hard stops
- Nothing goes on any platform until the owner creates the accounts and uploads by hand.
- No AI-upscaled documentary photos without a disclosure policy.
- No GPU spending without a costed proposal.
