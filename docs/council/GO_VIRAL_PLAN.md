# GO_VIRAL_PLAN — Growth panel

Growth panel proposal for the owner. Nothing is posted automatically. There is no ODDLIGHT audience data yet, so every threshold is an assumption to recalibrate after 10 posts. Virality can't be planned; many honest, measured attempts can.

## 1. Platforms and order
1. **YouTube Shorts + TikTok, same day, from the same clean master.**
   - Shorts: up to 3 min counts as a Short [Y1], so 006 (119.5 s) fits; science search traffic is durable; the description holds sources.
   - TikTok: fastest discovery for new accounts; natural home for the comedies.
2. **Instagram Reels, from day 4**, lagging three days so the captions use what we learned. Upload the clean master only. Instagram cuts recommendations for accounts that mostly repost [M2].
3. **Facebook Reels and X: not before day 30.** They need community management time the owner doesn't have yet.

Science and comedy on one account is a risk: keep comedy as a numbered series ("ODDLIGHT Office #n") and test a split (§3).

## 2. Launch plan
**Account setup (owner, by hand, on each platform):**
- [ ] Handle `oddlight` (or `oddlight.tv`) everywhere; personal/creator account, not business [T3]; ODDLIGHT mark as avatar.
- [ ] Bio (≤80 characters): "Strange true science, cited. Plus small cartoon disasters. AI narration."
- [ ] Link: none, or the repo's sources page.
- [ ] AI disclosure, **on every post that has a Kokoro voice:**
  - TikTok: "AI-generated content" toggle ON. The rule names realistic scenes/people and is silent on voice [T1][T2]; the charter makes us disclose anyway.
  - YouTube: Altered content / AI use → **Yes**; disclosure does not limit reach or monetization [Y2][Y3].
  - Instagram: "Label as made with AI"; Meta covers realistic AI audio [M1, snippet only].
  - Every caption ends with: "AI narration voice. Sources in comments."
- [ ] Always upload the clean master; never re-upload a file downloaded (watermarked) from another platform.

**First 14 days.** Max one original per day at **17:00 UTC** (unverified default; keep it fixed for comparable data, move it only on your own analytics).

| Day | YT + TikTok | Reels | Note |
|---|---|---|---|
| 1 | 001 Greenland shark (53.7 s) | — | strongest hook |
| 3 | 004 Pigeon CEO (26.0 s) | — | short; can loop |
| 4 | — | 001 | |
| 5 | 002 Tunguska (59.3 s) | — | |
| 6 | — | 004 | |
| 7 | 005 Worst Job Interview (60.5 s) | — | **Review #1** |
| 8 | — | 002 | |
| 9 | 003 Mariana Trench (59.5 s) | — | **re-cut first:** open on the 10,935 m line (b3), not on "the ocean seems to have no end" |
| 10 | — | 005 | |
| 11 | 006 Deep Coral (119.5 s) | — | **fix first:** caption box (REVIEW.md item 1) |
| 12 | Hook variant B of the best science post (Exp. 1) | 003 | only if it was rendered |
| 13 | — | 006 | |
| 14 | — | — | **Review #2** |

If a re-cut or a variant isn't ready, skip the slot. Don't post filler. Owner replies to comments in the first 2 hours.

**Packaging** (caption for TikTok/Reels; YT title = first-frame text unless given; facts from each production's cited `claims`):

| # | First-frame text | Caption / # | Pinned comment |
|---|---|---|---|
| 001 | "Born before the steam engine?" | "This shark may be older than the United States. Scientists aged it through its eyes." #: #greenlandshark #science #ocean #oddlight | "Nielsen et al., Science 353:702 (2016). Largest shark studied: 392 ± 120 years. Animated reconstruction, AI voice." |
| 004 | "Day 1: the pigeon is CEO" | "Quarterly profits up. Bread expenses down. ODDLIGHT Office #1" #: #comedy #animation #pigeon #oddlight | "Original cartoon. AI voices. Which department does he take over next?" |
| 002 | "80 million trees. No crater." | "1908: something exploded over Siberia and flattened ~2,000 km² of forest." #: #tunguska #history #space #oddlight | "Britannica; NASA Earth Observatory; APS News; Space.com. Animated reconstruction, AI voice." |
| 005 | "Astronaut interview: going badly" | "His only space experience: IKEA. ODDLIGHT Office #2" #: #comedy #animation #jobinterview #oddlight | "Original cartoon, fictional. Not affiliated with NASA or IKEA. AI voices." |
| 003 | "10,935 m down" (YT: "The Deepest Place on Earth") | "Challenger Deep: deeper than Everest is tall, and still not fully mapped." #: #marianatrench #deepsea #ocean #oddlight | "Greenaway et al. 2021, Deep-Sea Res. I 178:103644; NOAA. Animated reconstruction, AI voice." |
| 006 | "These corals are 2,000 years old" | "500 m down in the Gulf of Mexico, reefs that have never seen the sun." #: #deepsea #coral #noaa #oddlight | "Prouty et al. 2011, MEPS 423:101; White et al. 2012, PNAS. Real NOAA public-domain photos, animated depth. AI voice." |

The Everest comparison in 003 is new copy: 8,849 m < 10,935 m. It needs a citation added to `claims` before posting. The reality checker should also confirm that naming NASA and IKEA in 005 is acceptable. No logos are used.

## 3. Metrics and decision rules
Log per post and platform at 48 h and 7 d: 3-s hold (YT "viewed vs swiped away" [Y4]; TikTok retention curve at 0:03), avg % viewed, completion, curve drop timestamps, and shares, follows and comments per 1k views.

| Decision | Rule (council assumption) |
|---|---|
| **Make more like this** | 3-s hold ≥ 70 %, avg viewed ≥ 70 % (≤ 60 s) or ≥ 50 % (> 60 s), and either shares ≥ 5/1k or follows ≥ 3/1k |
| **Fix the hook, keep the topic** | 3-s hold < 60 %, but the viewers who stay finish at ≥ 50 % |
| **Kill the format** | 3 consecutive posts of that format with 3-s hold < 55 % **and** follows < 1/1k |
| **Split comedy to its own account** | by day 30, comedy follows/1k ≥ 2× science (or the reverse) |

**Weekly review (Sunday, 30 min, owner + chair):**
export CSVs → `metrics.csv` → mark each post's biggest retention drop and cause → one decision per format → start/stop at most one experiment → pick next week's topics (trend researcher checks Google Trends search interest).

## 4. Experiments, ranked (all at EUR 0)
| # | Hypothesis | How | Success |
|---|---|---|---|
| 1 | A number or contradiction in the first frame beats a scene-setting opener | Re-cut the weakest science hook into variant B (new opening line + text). Post it as a new, meaningfully different edit, max one per original | 3-s hold +10 points vs A |
| 2 | Series numbering raises follows | "ODDLIGHT Office #n" and "Deep Files #n" labels, with series playlists on YT | follows/1k +50 % vs unnumbered |
| 3 | Loopable endings raise avg % viewed | Engine option: the final frame matches frame 1 (Pigeon CEO first) | avg viewed > 100 % on ≤ 30 s posts |
| 4 | Answering comments in a video makes the comment section a source of topics | A 20–40 s reply video to the best real question, cited | comments/1k on the parent post doubles |
| 5 | Shorter science cuts complete better | A 35 s edit of 002 vs the 59 s master (YT only) | completion +15 points, follows not lower |
| 6 | Truthful "you'd guess wrong" prompts invite stitches | End card: "Guess the age before the reveal," with the reveal inside the video | stitches/duets > 0, shares/1k +30 % |
| 7 | The posting slot matters less than the hook | Alternate 12:00 and 17:00 UTC for 2 weeks | difference < 20 % → stop testing times |
| 8 | Cover text helps the Reels grid | Cover with ≤ 3 words in the centre 1080×1350 crop | profile-visit → follow rate |

## 5. Risks and rules
- **AI labels:** disclose on every AI-voiced post (§2). Unlabeled realistic AI content can be removed, restricted or auto-labeled [T2]. YouTube and TikTok also read C2PA metadata [Y3][T1].
- **Misleading content:** keep ranges ("392 ± 120"); covers never promise what the video doesn't show.
- **Reused/inauthentic content:**
  - TikTok bars "unoriginal or reused material without anything new" from the For You feed [T2].
  - YouTube demonetizes template-like, mass-produced channels across the whole channel [Y5].
  - So vary formats, write each script fresh, cross-post only clean masters.
- **Copyright:** CC0/public-domain imagery logged in `asset_licenses.json`, synth music, no commercial trending sounds or third-party characters.
- **Monetization (not a goal before day 90):**
  - YPP: 1,000 subscribers + 10 M Shorts views in 90 days [Y6]. From 1 Feb 2027 this rises to 20 M for new applicants, and 10 M/90 days becomes the bar for Shorts ad revenue [Y7].
  - TikTok Creator Rewards: 10k followers, 100k views in 30 days, videos ≥ 1 min [T3, third-party only, unverified].
- **The council never:** buys followers, views or likes; joins engagement pods; fakes facts, urgency or giveaways; impersonates; posts or schedules; or handles passwords.

## 6. Engine and pipeline additions
1. Per-platform export presets (clean master, cover crops, UI safe-zone check).
2. `hook_variants` in `project.json`: render A/B openings without a full re-render.
3. `delivery/packaging.json`: title, first-frame text, caption, hashtags, pinned comment, disclosure, generated from `claims` (003–006 `publishing` blocks are empty today).
4. Caption box/shadow (006 REVIEW item 1), `loop_end`, series badge.
5. `tools/analytics/import.py`: owner's manual CSV exports → `metrics.csv` → §3 decision table. No platform logins.
6. Posting-log template (date, platform, file hash, disclosure state).

## Sources (accessed 2026-12-02)
- [T1] TikTok Transparency, AI-generated content: https://www.tiktok.com/transparency/en/supporting-responsible-transparent-ai-generated-content/
- [T2] TikTok Community Guidelines, Integrity & Authenticity: https://www.tiktok.com/community-guidelines/en/integrity-authenticity
- [T3] Creator Rewards terms. **Not verified at source**; third-party summaries only, e.g. https://buffer.com/resources/tiktok-creativity-program/
- [Y1] YouTube Help, three-minute Shorts: https://support.google.com/youtube/answer/15424877
- [Y2] YouTube Help, disclosing altered or synthetic content: https://support.google.com/youtube/answer/14328491
- [Y3] YouTube Blog, improving AI labels (2026): https://blog.youtube/news-and-events/improving-ai-labels-viewers-creators/
- [Y4] YouTube Studio's "viewed vs swiped away" metric: **not re-verified** this session
- [Y5] YouTube channel monetization policies (inauthentic content): https://support.google.com/youtube/answer/1311392 (via search; July 2026 clarification reported by https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/)
- [Y6] YPP eligibility: https://support.google.com/youtube/answer/72851
- [Y7] YouTube Blog, YPP updates for 2027 (10 Aug 2026): https://blog.youtube/news-and-events/youtube-partner-program-updates-2027-new-opportunities-earn/
- [M1] Meta/Instagram Help, AI labels: https://help.instagram.com/761121959519495 (**page did not render**; wording from a search snippet)
- [M2] Instagram originality update, reported by https://tubefilter.com/2026/04/30/instagram-removes-algorithm-recommendations-repost-content-aggregator. A watermark-specific penalty in 2026 is **not verified**.

**Not verified:** best posting times, the Reels maximum length for 006 (check in the app), TikTok's exact rule on AI voices, and Creator Rewards terms at source.
