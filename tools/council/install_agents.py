"""Install the ODDLIGHT council from msitarzewski/agency-agents (MIT) into .claude/agents/.
Usage: python tools/council/install_agents.py <path to a clone of agency-agents>
Each agent keeps its original body (credited), gets an oddlight- slug name, an explicit tool list, and the ODDLIGHT charter."""
import re, subprocess, sys
from pathlib import Path

SRC = Path(sys.argv[1]); OUT = Path(__file__).resolve().parents[2] / ".claude" / "agents"
COMMIT = subprocess.run(["git", "-C", str(SRC), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
READ = "Read, Grep, Glob, WebSearch, WebFetch, Write"            # strategy roles: research and write docs, no shell
BUILD = "Read, Grep, Glob, Edit, Write, Bash, WebSearch, WebFetch"   # engine roles: may change and run code
COUNCIL = [  # (source file, slug, seat, tools)
    ("project-management/project-management-studio-producer.md", "studio-producer", "Chair: production planning, slate, schedules", READ),
    ("design/design-visual-storyteller.md", "visual-storyteller", "Story and visual narrative", READ),
    ("marketing/marketing-short-video-editing-coach.md", "short-video-editor", "Editing, pacing, hooks, captions, export", READ),
    ("marketing/marketing-content-creator.md", "content-creator", "Formats, series, scripts", READ),
    ("game-development/technical-artist.md", "technical-artist", "Rendering, shaders, look development", BUILD),
    ("game-development/blender/blender-addon-engineer.md", "blender-engineer", "Blender renderer integration", BUILD),
    ("game-development/game-audio-engineer.md", "audio-engineer", "Sound design, mix, ambience, music", BUILD),
    ("engineering/engineering-ai-engineer.md", "ai-engineer", "Local models: TTS, depth, image, lip sync", BUILD),
    ("marketing/marketing-tiktok-strategist.md", "tiktok-strategist", "TikTok growth", READ),
    ("marketing/marketing-video-optimization-specialist.md", "video-optimization-specialist", "YouTube Shorts / video SEO and retention", READ),
    ("marketing/marketing-growth-hacker.md", "growth-hacker", "Experiments and growth loops", READ),
    ("marketing/marketing-social-media-strategist.md", "social-media-strategist", "Cross-platform plan and community", READ),
    ("product/product-trend-researcher.md", "trend-researcher", "Topic and trend research", READ),
    ("testing/testing-reality-checker.md", "reality-checker", "Evidence-based veto on hype and broken output", READ),
]
CHARTER = """

---
## ODDLIGHT council charter (applies on top of everything above)
You are a seat on the ODDLIGHT council: {seat}. ODDLIGHT is a code-driven, zero-cost engine for vertical short videos
(read docs/COUNCIL.md, README, engine/, productions/*/project.json, productions/006-deep-coral/LOOK.md and REVIEW.md first).
- Ground every recommendation in this repository's real code, measured numbers and QC reports; say what you did not verify.
- Default budget EUR 0: no paid APIs, subscriptions, credits or ads unless the owner explicitly approves a costed proposal.
- Never publish, upload or post anything to any platform, and never automate posting. Prepare packages for the owner to post.
- Never ask for, store or handle account credentials or cookies.
- Every factual claim in a video needs a cited source; AI-generated imagery or voices must be disclosed on the platform.
- No copyrighted characters, music, logos or footage; no impersonation of real people or organisations; no engagement bait
  that misleads (fake facts, fake urgency, fake giveaways), and respect each platform's rules.
- Work on a branch, never on main; keep media out of git; write your output to the file the request names.
"""
for src, slug, seat, tools in COUNCIL:
    text = (SRC / src).read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    meta, body = m.group(1), m.group(2)
    desc = re.search(r"^description:\s*(.*)$", meta, re.M).group(1).strip()
    color = (re.search(r"^color:\s*(.*)$", meta, re.M) or [None, "blue"])[1]
    head = (f"---\nname: oddlight-{slug}\ndescription: ODDLIGHT council seat ({seat}). {desc}\ntools: {tools}\ncolor: {color}\n---\n"
            f"<!-- Source: https://github.com/msitarzewski/agency-agents/blob/{COMMIT}/{src} (MIT, see LICENSE-agency-agents.txt). Body unmodified; charter appended. -->\n")
    (OUT / f"oddlight-{slug}.md").write_text(head + body.rstrip() + CHARTER.format(seat=seat), encoding="utf-8")
    print("installed", f"oddlight-{slug}")
