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
| `lib/db` | SQLite connection and schema. The page store: save a page to disk plus a row, and answer "do I have a copy of this URL younger than N?". Reading and writing rows for each contract. | Downloads. Calls the LLM. Decides what is worth saving. | contracts | Not built |
| `lib/llm` | The single place that calls the Anthropic API. Logs tokens and cost per call. | Knows prompts' meaning. | anthropic | Not built |
| `contracts/` | Data shapes only: Item, Page, Lead, Fact, Draft, Check, Status. | Logic. I/O. | pydantic | Item built |
| `config/` | `env.py`: secrets and paths. `sources/`: which feeds to read. | Logic beyond loading and validating. | pydantic, yaml | Built |
| `stages/sources` | The pull step: for each configured source, get its page, parse it into Items, save the Items. Contains the feed parser, a pure function from XML text to Items. | Talks to HTTP or SQLite directly. It uses lib. | lib, config, contracts | Not built |
| `stages/picker` ... `report` | One business step each, as in the diagram. | Import another stage's internals. | lib, config, contracts | Not built |
| `scripts/` | Reads `env`, builds the fetcher and the store, passes them into stages, runs stages in order. | Business logic. | everything | Not built |

## 3. Where data is saved, and by whom

| Data | Written by | Stored in |
|---|---|---|
| Downloaded page or feed file | the page store in `lib/db`, called by whoever fetched it | file under `data/pages/` plus a `pages` row (url, time, status, path) |
| Pasted text (Capture) | the capture script, through the same page store | same as above |
| Items | `stages/sources` | `items` |
| Leads and the reason | `stages/picker` | `leads` |
| Facts, each tied to a page | `stages/researcher` | `facts` |
| Drafts and checks | writer and checker stages | `drafts`, `checks` |
| Lead status | the user, through scripts or Telegram buttons | `leads.status` |

The fetcher saves nothing. Saving a page, whether for politeness or as evidence for the checker, is one thing done in one place.

## 4. How a page gets fetched (the one place two lib pieces meet)

A stage needs a page. The steps are always the same:

1. Ask the page store for a copy younger than N seconds. If there is one, use it.
2. Otherwise ask the fetcher for the URL.
3. If the result is a 200, give it to the page store to save.
4. Return the page.

Both `stages/sources` and `stages/researcher` need this. Putting it in each stage would duplicate it, and putting it inside `lib/http` or `lib/db` would make one know about the other.

**Decision needed:** where does it live?

- **Recommended:** one small file, `lib/pages.py`, containing a `load_page(url, max_age)` helper built from a fetcher and a store. It is the only lib file allowed to import other lib pieces, and it contains no business rules.
- Alternative: each stage calls fetcher and store itself. More repetition, no new file.

## 5. Rules this draft assumes

- `lib/` never imports from `stages/`. Stages never import another stage's internals.
- `lib/http` and `lib/db` do not import each other. Only `lib/pages.py` knows both.
- Only `scripts/` reads `config/env.py`. Everything else receives paths and settings as arguments, so tests use a temp folder.
- Pure logic, such as the feed parser, takes text in and returns objects out. No I/O inside it, so it is easy to test with saved files.
- Tests sit next to the code, only for logic that can fail quietly.
- A type that is only one tool's return value stays with that tool (`FetchResult`). A type that flows between stages or is stored goes in `contracts/`.

## 6. Open questions

1. Where does the "fetch through the store" helper live (section 4)?
2. Is `lib/db` one thing (connection, schema, page store) or two (`lib/db` and `lib/store`)? One for now; split when it grows.
3. Should the page store keep old versions of a page when it is fetched again (history for the checker), or overwrite? Evidence suggests keep them; simplicity suggests overwrite.
4. Does the feed parser stay inside `stages/sources`, or become its own stage-like folder? Inside for now.

## 7. Changes this causes elsewhere

- `01_design.md` section 3, "When data is saved": the Fetcher no longer saves pages. The page store does.
- `01_design.md` section 10, item 1 ("fetcher with cache and robots check"): the fetcher has robots and throttle; the cache lives in the page store.
- README structure: add `lib/pages.py` if question 1 is answered as recommended.
