<p align="center"><img src="assets/logo.svg" alt="Network Agent" width="560"></p>

# Network Agent

A configurable networking agent: describe who you want to meet and where to look; it finds targets from public sources, researches them, drafts a message and fact-checks it.

**Status: design only. Nothing is built yet.** First use is research for Saudi and UAE startup founders, as a one-week proof-of-work project.

![Architecture](docs/02-design/architecture.png)

## How it works

One run goes left to right: the user starts it, code downloads and parses five RSS feeds, an LLM picks real funding-news leads, another fetches and reads each company's public pages into a fact sheet, a writer drafts a short message, a checker tests every claim against the saved pages, and Telegram cards go to the user's phone. The user reviews and sends every message by hand. The agent never contacts anyone.

## Rules

- Public web only, read only, no logins. Respects robots.txt, one request per second per host, every page cached.
- No LinkedIn or X automation. Those enter only by pasting text.
- Every claim in a draft must trace to a saved page.
- Honest results: real numbers and known failures will go in a case study and a LOG.md.

## Stack (planned)

Python 3.12, uv, Anthropic SDK (Haiku for lead picking, Sonnet for the rest), httpx, feedparser, trafilatura, pydantic, SQLite, pytest. No agent framework.

## Docs

- [Sources](docs/01-research/01_sources.md): the five feeds and what was skipped, and why
- [Design](docs/02-design/01_design.md): components, data flow, evals, one-week scope
