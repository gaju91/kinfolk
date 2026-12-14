<p align="center"><img src="assets/logo.svg" alt="Kinfolk" width="560"></p>

# Kinfolk

Kinfolk is a configurable networking agent: describe who you want to meet and where to look; it finds targets from public sources, researches them, drafts a message and fact-checks it.

**Status: the pipeline runs end to end** (sources, lead picker, researcher, writer with its checker, and Telegram cards), with an eval for each step that calls a model. Status commands and Telegram buttons are next. First use is research for Saudi and UAE startup founders, as a one-week proof-of-work project.

![Kinfolk pipeline: built steps are green, planned steps are dashed](docs/02-design/architecture.svg)

*Open [the diagram](docs/02-design/architecture.svg) directly in a browser to hover and click each node for details.*

## How it works

One run goes left to right: the user starts it, code downloads and parses four RSS feeds, an LLM picks real funding-news leads, another fetches and reads each company's public pages into a fact sheet, a writer drafts a short message, a checker tests every claim against the fact sheet, and Telegram cards go to the user's phone. The user reviews and sends every message by hand. The agent never contacts anyone.

## Rules

- Public web only, read only, no logins. Respects robots.txt, honest user agent, no crawling (a few requests per run). Pages are read once and dropped; only exact quotes are kept.
- No LinkedIn or X automation. Those enter only by pasting text.
- Every claim in a draft must trace to an exact quote on a company page.
- Honest results: real numbers and known failures will go in a case study and a LOG.md.

## Stack (planned)

Python 3.12, uv, Anthropic SDK (Haiku for lead picking, Sonnet for the rest), httpx, feedparser, trafilatura, pydantic, SQLite, pytest. No agent framework.

## Proposed structure (partly built)

This is the planned layout. Folders and files are added as they are built. Built so far: `config/env.py`, `config/sources/`, `contracts/items.py`.

```
kinfolk/
├── scripts/                # the commands you run, outside src
│   ├── run.py              # runs the stages in order
│   ├── mark.py             # set lead status
│   └── add.py              # add a source or capture pasted text
├── src/kinfolk/
│   ├── config/
│   │   ├── env.py          # secrets and env values, validated (pydantic-settings)
│   │   └── sources/        # which feeds to read
│   │       ├── __init__.py       # front door
│   │       ├── sources.py        # loads and validates sources.yml
│   │       ├── sources.yml       # the feeds you edit
│   │       └── test_sources.py
│   ├── contracts/          # shared data shapes, one file per concept
│   │   ├── items.py  test_items.py
│   │   └── lead.py  fact.py  draft.py  check.py  status.py
│   ├── lib/                # shared tools used by any stage
│   │   ├── llm/            # the single place that calls the LLM
│   │   ├── db/             # SQLite: migrations, items, leads
│   │   └── http/           # fetcher: honest user agent, robots.txt
│   └── stages/             # one folder per step in the diagram
│       ├── sources/        # fetch and parse feeds and pages
│       ├── picker/         # Lead Picker
│       ├── researcher/     # Researcher
│       ├── writer/         # Writer, with the Checker in writer/check
│       └── report/         # Telegram cards
├── evals/                  # labeled sets and scoring scripts, per stage
├── data/                   # gitignored: the SQLite database
├── docs/   assets/   LOG.md   README.md   pyproject.toml
```

Rules the layout is meant to enforce:

- A stage can use `lib/`, `config/` and `contracts/`. It never imports another stage's internals.
- `contracts/` holds data shapes only: no logic and no I/O.
- Anything that touches the network, the database or the LLM goes through `lib/`.
- Each stage starts as one file. When it grows, it becomes a folder of the same name with an `__init__.py` as its front door.
- Tests live next to the code they test (`test_*.py` in the same folder), and only for logic that can fail quietly. Saved feed files for tests sit in a `fixtures/` folder beside the test.
- Behavior comes from the config files. The code does not mention Saudi, founders or funding.
- Only `scripts/` reads `config/env.py`; everything else gets paths and settings passed in as arguments, so tests use a temp folder and never touch `data/`.
- `evals/` depends on `src/`, never the other way round.

## Docs

- [Sources](docs/01-research/01_sources.md): the four feeds and what was skipped or parked, and why
- [Design](docs/02-design/01_design.md): components, data flow, evals, one-week scope
