# Kinfolk: who owns what (draft 1, for review)

Status: proposal. Nothing here changes code until it is agreed. Edit anything that feels wrong; the point is that every file has one obvious home before we write more.

## 1. The layers

Dependencies point down only. A layer never imports from a layer above it.

```
scripts/                 wires things together, the only place that reads env
   |
stages/                  business steps: sources, picker, researcher, writer, checker, report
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
| `lib/db` | SQLite connection and schema. The page store: save every downloaded page as a row (url, time, text) and keep old copies. Reading and writing rows for each contract. | Downloads. Calls the LLM. Decides what is worth saving. | contracts | Not built |
| `lib/llm` | The single place that calls the Anthropic API. Logs tokens and cost per call. | Knows prompts' meaning. | anthropic | Not built |
| `contracts/` | Data shapes only: Item, Page, Lead, Fact, Draft, Check, Status. | Logic. I/O. | pydantic | Item built |
| `config/` | `env.py`: secrets and paths. `sources/`: which feeds to read. | Logic beyond loading and validating. | pydantic, yaml | Built |
| `stages/sources` | The pull step: for each configured source, get its page, parse it into Items, save the Items. Contains the feed parser, a pure function from XML text to Items. | Talks to HTTP or SQLite directly. It uses lib. | lib, config, contracts | Not built |
| `stages/picker` ... `report` | One business step each, as in the diagram. | Import another stage's internals. | lib, config, contracts | Not built |
| `scripts/` | Reads `env`, builds the fetcher and the store, passes them into stages, runs stages in order. | Business logic. | everything | Not built |

## 3. Where data is saved, and by whom

| Data | Written by | Stored in |
|---|---|---|
| Downloaded page or feed file | the page store in `lib/db`, called by whoever fetched it | a `pages` row (url, time, text), in the same SQLite file |
| Pasted text (Capture) | the capture script, through the same page store | same as above |
| Items | `stages/sources` | `items` |
| Leads and the reason | `stages/picker` | `leads` |
| Facts, each tied to a page | `stages/researcher` | `facts` |
| Drafts and checks | writer and checker stages | `drafts`, `checks` |
| Lead status | the user, through scripts or Telegram buttons | `leads.status` |

The fetcher saves nothing. Saving a page, as evidence for the checker, is one thing done in one place: the page store.

## 4. How a page gets fetched and saved

A stage that needs a page does two things, in its own code:

1. Ask the fetcher for the URL.
2. If the result is a 200, give the text to the page store to save.

There is no "use a cached copy" step. A downloaded feed has already been parsed into items, and the items table skips duplicates, so re-reading an old copy adds nothing. The saved pages exist as evidence, not as a cache. If a later stage needs "the latest copy of this URL", add that method then.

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

Decided: the page store keeps old copies of a page (history, for the checker). It has no freshness or cache logic.

## 7. Changes this causes elsewhere

- `01_design.md` section 3, "When data is saved": the Fetcher no longer saves pages. The page store does.
- `01_design.md` section 10, item 1 ("fetcher with cache and robots check"): the fetcher has the robots check only. There is no cache and no throttle.
