# AI Media Brand — Production System

An original, faceless, AI-assisted short-form documentary brand, plus the pipeline that produces it.

**Status:** engine v0.2. Phase 1 docs are complete, and the generalized production engine is built and tested.
- `001-greenland-shark` (v1 pilot) is preserved as the benchmark.
- `002-tunguska` was produced with the same engine.

## Quick start

```bash
python -m engine doctor
```

```bash
python -m engine produce --project productions/002-tunguska
```

- Installation: [docs/INSTALL.md](docs/INSTALL.md)
- Pipeline and resumability: [docs/pipeline.md](docs/pipeline.md)
- QC rules: [docs/qc.md](docs/qc.md)
- Talking-avatar generation: [docs/avatar.md](docs/avatar.md)
- Layout: `engine/` (Python package and the `three/` renderer), `productions/<id>/` (project.json, scenes, assets.json), `customers/<id>/` (brand), `tests/`, `.github/workflows/ci.yml`

## Phase 1 deliverables

| # | Deliverable | File |
|---|---|---|
| 1 | Repository research report | [docs/phase1/01-repository-research.md](docs/phase1/01-repository-research.md) |
| 2 | Technical architecture | [docs/phase1/02-architecture-and-stack.md](docs/phase1/02-architecture-and-stack.md) |
| 3 | Three brand concepts | [docs/phase1/03-brand-concepts.md](docs/phase1/03-brand-concepts.md) |
| 4 | Content niche, directions, testing plan, 30 ideas | [docs/phase1/04-content-strategy.md](docs/phase1/04-content-strategy.md) |
| 5 | Three sample scripts | [docs/phase1/05-sample-scripts.md](docs/phase1/05-sample-scripts.md) |
| 6–8 | Pilot storyboard and per-scene motion prompts | [docs/phase1/06-storyboard-and-motion-prompts.md](docs/phase1/06-storyboard-and-motion-prompts.md) |
| 9 | Video generation stack | [docs/phase1/02-architecture-and-stack.md](docs/phase1/02-architecture-and-stack.md) |
| 10 | Budget (3 scenarios) | [docs/phase1/07-budget.md](docs/phase1/07-budget.md) |
| 11–12 | Roadmap and limitations | [docs/phase1/08-roadmap-and-limitations.md](docs/phase1/08-roadmap-and-limitations.md) |
| — | Zero-cost route, Fern analysis, prompt-motion.com findings | [docs/phase1/09-zero-cost-route-fern-motion-site.md](docs/phase1/09-zero-cost-route-fern-motion-site.md) |

## Security

Secrets live only in `.env` (git-ignored) or the environment's secret store. Never commit credentials, tokens or private analytics.
