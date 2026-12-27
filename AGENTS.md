# Working on Product Backlog Designer

Instructions for people and AI agents that change this repository. To **use** the skill, read [SKILL.md](SKILL.md).

## Before you change anything

- Read [docs/architecture.md](docs/architecture.md) and [docs/agent-runtime-boundaries.md](docs/agent-runtime-boundaries.md): agents judge, the runtime proves. Do not move one side's work to the other.
- Fixes for defects found while using PBD in another project follow [docs/upstream-maintenance.md](docs/upstream-maintenance.md).
- Synthetic data only. No live tracker access, no credentials, no private sources. Tags and releases need an explicit request from the owner.

## Checks (local; there is no test pipeline on GitHub)

```sh
python tools/sync_skill_assets.py     # after editing SKILL.md, docs, entrypoints or procedures
ruff check . && ruff format --check .
python -m mypy
python -m pytest
```

Interface texts live in `src/pbd/render/locales/` and must exist in Portuguese, English and Spanish.

## The public face: README, site, screenshots and GIF

The site is <https://soturine.github.io/product-backlog-designer/>. Every push to `main` rebuilds and publishes it (`.github/workflows/site.yml`). Version, test count, gate count and the live example report come from the repository, so they follow by themselves. The words, the screenshots and the GIF do not.

**Before finishing any change, ask whether it makes the README, the site or an image untrue.** If a mode, output, limit, install step or the look of the report changed, update them in the same pull request:

| What changed | What to update |
|---|---|
| A mode, output, limit or install step | `site/page.html` and both READMEs (`README.md`, `README.pt-BR.md`) |
| The report | `python tools/build_examples.py`, then `python tools/screenshot_report.py` |
| The first screen of the site or the report | `python site/capture.py` (GIFs, site screenshots, social card; needs Playwright and ffmpeg) |

- `site/page.html` holds both languages together, as `[[English||Português]]`. Never change one alone.
- Check it with `python site/build.py`, which fails on a missing fact, translation, file or anchor, and open `site/_out/index.html` through a local server in light, dark and phone width.
- Write for two readers: someone who never saw a backlog tool must understand the first screen; a recruiter or engineer must find real numbers and links to evidence. Plain words, no jargon without explanation, no claim without evidence, limits stated.
- `site/build.py`, `site/capture.py`, `site/layout.html`, `site/assets/base.css`, `head.js` and `app.js` are the same in the three sibling repositories (PBD, FTD, FTE). Change them in all three or in none.
