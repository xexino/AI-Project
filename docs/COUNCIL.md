# The ODDLIGHT council

Fourteen specialist agents, adapted from [msitarzewski/agency-agents](https://github.com/msitarzewski/agency-agents) (MIT, commit `8ae6164`), installed in `.claude/agents/oddlight-*.md`. Re-install or update with:

```bash
python tools/council/install_agents.py <path to a clone of agency-agents>
```

Each file keeps the original agent text, credited, and adds:
- an `oddlight-` name;
- an explicit tool list (strategy seats cannot run shell commands);
- the **ODDLIGHT charter**: €0 unless approved; never publish or post; no credentials; cited facts; AI disclosure; no copyrighted assets; branch-only work; media out of git.

## Seats
| Panel | Agent | Seat |
|---|---|---|
| **Chair** | `oddlight-studio-producer` | slate, priorities, schedules; turns panel output into a plan |
| **Story and edit** | `oddlight-visual-storyteller` | narrative and visual storytelling |
| | `oddlight-content-creator` | formats, series, scripts |
| | `oddlight-short-video-editor` | hooks, pacing, captions, export settings |
| **Engine and look** | `oddlight-technical-artist` | rendering, shaders, the stills-2.5D look, LOOK presets |
| | `oddlight-ai-engineer` | local models (Kokoro, depth, lip sync, upscaling) |
| | `oddlight-blender-engineer` | the planned `renderer: blender` |
| | `oddlight-audio-engineer` | ambience, score, ducking, loudness |
| **Growth** | `oddlight-tiktok-strategist` | TikTok |
| | `oddlight-video-optimization-specialist` | YouTube Shorts, retention, metadata |
| | `oddlight-social-media-strategist` | cross-platform plan, community |
| | `oddlight-growth-hacker` | experiments, loops, metrics |
| | `oddlight-trend-researcher` | topics and timing |
| **Veto** | `oddlight-reality-checker` | evidence-based review; blocks hype, unverifiable claims and broken output |

## How to use it
In Claude Code, ask for a seat by name, for example "use oddlight-tiktok-strategist to …", or ask for a council session. The standard session:
1. The three panels each write one document in `docs/council/`.
2. The reality checker reviews them (`docs/council/REALITY_CHECK.md`).
3. The chair merges them into `docs/council/COUNCIL_PLAN.md`, with items needing owner approval marked.

## What the council may not do
- Post, upload or schedule anything on any platform.
- Create accounts, or ask for passwords, cookies or tokens.
- Spend money or start a paid trial without an approved, costed proposal.
- Push to `main` or merge without the owner.

## Where the videos are
On the owner's instruction (2026-12-02), finished MP4s are public on the [`videos` branch](https://github.com/xexino/AI-Project/tree/videos):
- hand-made productions 001–006 are at the root;
- factory videos are under `factory/`, each with a posting sidecar `.json`.

Videos are never committed to the code branches.

## The factory (autonomous)
- A scheduled council run fires five times a day (01:23, 06:23, 11:23, 19:23 and 23:23 UTC) into one long-lived worker session that has push access to this repo. Each run:
  - checks the last renders and fixes failures;
  - refills `factory/QUEUE.md` when it runs low;
  - writes 2 cited specs, reviewed by one reality-checker pass (kept lean to stay inside usage limits);
  - pushes them to `claude/tender-dirac-duack6`.
- The [`factory` workflow](../.github/workflows/factory.yml) renders them on free GitHub runners and commits the QC-passed MP4s to `videos/factory/`.
- Nothing is posted to any platform; the owner posts by hand.
- To stop it, disable the scheduled task "ODDLIGHT council factory run" in claude.ai.
