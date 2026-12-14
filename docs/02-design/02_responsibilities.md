# Kinfolk: who owns what (draft 1, for review)

Status: proposal. Nothing here changes code until it is agreed. Edit anything that feels wrong; the point is that every file has one obvious home before we write more.

## 1. The layers

Dependencies point down only. A layer never imports from a layer above it.

```
scripts/                 wires things together, the only place that reads env
   |
stages/                  business steps: sources, picker, researcher, writer (with its checker), report
   |
lib/                     tools with no knowledge of the pipeline: http, db, llm
   |
contracts/  config/      shared data shapes, and settings
```

Short test for any file: if it mentions funding, leads, founders or a source, it is a stage. If it works the same for any URL, any row or any prompt, it is lib.

## 2. What each piece owns

| Piece | Owns | Never does | Depends on | Status |
|---|---|---|---|---|
| `lib/http/fetcher` | Downloading one URL politely: honest user agent, robots.txt check, one request per second per host, timeout. Returns a `FetchResult`. | Saves anything. Knows what the URL is for. Parses. | httpx | Plain fetch built. Throttle and robots next |
| `lib/db` | SQLite connection and schema. Reading and writing rows for each contract: items now, leads and facts later. | Downloads. Calls the LLM. Decides what is worth saving. | contracts | Not built |
| `lib/llm` | The single place that calls the Anthropic API. Logs tokens and cost per call. | Knows prompts' meaning. | anthropic | Not built |
| `contracts/` | Data shapes only: Item, Lead, Fact, Draft, Check, Status. | Logic. I/O. | pydantic | Item built |
| `config/` | `env.py`: secrets and paths. `sources/`: which feeds to read. | Logic beyond loading and validating. | pydantic, yaml | Built |
| `stages/sources` | The pull step: for each configured source, get its page, parse it into Items, save the Items. Contains the feed parser, a pure function from XML text to Items. | Talks to HTTP or SQLite directly. It uses lib. | lib, config, contracts | Not built |
| `stages/picker` ... `report` | One business step each, as in the diagram. | Import another stage's internals. | lib, config, contracts | Not built |
| `scripts/` | Reads `env`, builds the fetcher and the database connection, passes them into stages, runs stages in order. | Business logic. | everything | Not built |

## 3. Where data is saved, and by whom

| Data | Written by | Stored in |
|---|---|---|
| Items, with a `status` of new, skipped or picked | `stages/sources` writes them, `stages/picker` sets the status | `items` |
| Leads and the reason | `stages/picker` | `leads` |
| Facts (the claim, the exact quote, the source URL and date), contacts the company or person published, and the website | `stages/researcher` | `leads` (JSON columns `facts` and `contacts`, plus `website`; `status` becomes `researched`) |
| Drafts and checks | writer stage (`writer/check` checks each draft) | `leads`: `draft`, `problems`, status `drafted` or `flagged` |
| Lead status | the user, through scripts or Telegram buttons | `leads.status` |

The fetcher saves nothing, and downloaded pages are not saved anywhere. Feed text is parsed into items and dropped. Company page text is read once by the researcher and dropped after each fact's exact quote has been checked against it.

## 4. How a page gets fetched and used

A stage that needs a page does two things, in its own code:

1. Ask the fetcher for the URL.
2. If the result is a 200, use the text (parse it, or extract facts from it). Nothing is saved except what the stage produces: items, or facts with their quotes.

There is no cache. A feed's items are deduplicated by link, so downloading it again adds nothing new.

## 5. Rules this draft assumes

- `lib/` never imports from `stages/`. Stages never import another stage's internals.
- `lib/http` and `lib/db` do not import each other. Only a stage uses both.
- Only `scripts/` reads `config/env.py`. Everything else receives paths and settings as arguments, so tests use a temp folder.
- Pure logic, such as the feed parser, takes text in and returns objects out. No I/O inside it, so it is easy to test with saved files.
- Tests sit next to the code, only for logic that can fail quietly.
- A type that is only one tool's return value stays with that tool (`FetchResult`). A type that flows between stages or is stored goes in `contracts/`.

## 6. Open questions

1. Is `lib/db` one thing (connection, migrations, repositories) or two? One for now; split when it grows.
2. Does the feed parser stay inside `stages/sources`, or become its own stage-like folder? Inside for now.

Decided: there is no page store. Facts carry an exact quote and a URL, and plain code checks the quote appears in the page text before the fact is saved. The checker tests drafts against the fact sheet.

## 7. Changes this causes elsewhere

- `01_design.md` section 3, "When data is saved": the Fetcher saves nothing, and facts carry exact quotes.
- `01_design.md` section 10, item 1 ("fetcher with cache and robots check"): the fetcher has the robots check only. There is no cache and no throttle.
