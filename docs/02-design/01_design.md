# Kinfolk: design (draft 2)

Status: design discussion, nothing built yet. Everything below is a plan, not a result.

## 1. Problem

Contacting about 10 Saudi/UAE startup founders with a specific, accurate, personal first message takes hours by hand. Chat tools can draft messages, but they give no record of where each claim came from, no memory between runs, and no measured quality.

Long-term idea: a configurable networking system where a user describes who they want to meet and where to look. First use: Saudi/UAE startup founders, for the author's own outreach.

Positioning: this is proof of work, not a product that beats chat. The unique part is grounding (every claim traced to an exact quote from a company page), memory (leads, status, follow-ups) and measurement (evals, cost per lead).

## 2. Hard rules

- Read-only public web. No logins. Respect robots.txt, honest User-Agent, no crawling (a few requests per run), save every downloaded page.
- The system never contacts anyone. The user sends every message. Telegram buttons approve, edit, skip, or copy-and-mark-sent. They never send to a founder.
- No LinkedIn or X automation. They enter only through manual capture (the user pastes or saves text).
- Only contact details that the company or the person published themselves on a public page. Never guessed (no email patterns), never bought, never scraped from LinkedIn or X. Each contact keeps the page it came from.
- No code, data or ideas from the author's employers.
- Secrets live in .env and are never printed or committed.
- Honesty: real numbers, known failures, a LOG.md.

## 3. Solution shape and architecture

A staged pipeline with two real agent loops (writer and checker). Stages that are mostly plain code stay plain code.

![Architecture: swimlane diagram](architecture.png)

The diagram reads left to right, top to bottom. It starts at the User (START) and ends when the User sends the message by hand (END). Numbers are the order of one run.

### Lanes (who or where)

| Lane | Meaning |
|---|---|
| User | The person: runs the agent from a terminal, reviews cards on a phone, sends the final message by hand |
| Cloud APIs | Services outside the user's machine: the Anthropic Messages API and the Telegram Bot API |
| Agents (LLM) | The steps that call a model: Lead Picker, Researcher, Writer, Checker, Profile builder |
| Code | Plain code with no model: agent CLI, Fetcher, Parser, Report (Telegram cards), and the Local store |
| Public internet | Read-only public sources: RSS feeds (4 feeds, one source type) and company websites |

The dashed "User's Mac" box covers the Agents and Code lanes. Nothing inside it accepts inbound connections; it only makes outbound calls. The Local store (one SQLite file) is read and written by every step.

### Steps

1. The user runs `agent run` (START).
2. The CLI tells the Fetcher to get the configured feeds.
3. HTTPS GET from the Fetcher to the 4 RSS feeds. The raw XML goes to the Parser.
4. The Parser turns the XML into clean items (title, link, date, source, summary), drops duplicates, and saves them.
5. Lead Picker (small LLM) keeps only items that are real funding news for a fitting company.
6. Picked leads go to the Researcher.
7. The Researcher asks the Fetcher for the company's about, careers and press pages.
8. HTTPS GET to the company sites. The page text is read once and not saved.
9. The Researcher is a short tool-calling loop (about 8 turns, about 5 fetches). The LLM chooses which of the company's own pages to read, and records facts and contacts through tools. Plain code fetches, stays on the company's domain, checks each quote appears in the page, and checks each contact string appears in the page's raw HTML. The result is one `Research` per lead: website, facts, contacts, pages read, and why it stopped.
10. The Writer (LLM) drafts a 60 to 80 word message from the fact sheet plus the Profile builder's "user and style" file.
11. The Checker (LLM) tests each claim against the fact sheet. A failed draft goes back to the Writer once; after that it is flagged for the human.
12. The Report formats one card per drafted or flagged lead (the message, the quote behind each sentence, the contacts, and the check's problems if flagged).
13. The bot sends cards to the Telegram Bot API over HTTPS and polls it for button taps (the Mac makes the calls out; nothing comes in).
14. The Bot API pushes cards to the Telegram app. The user reviews, approves, edits or skips, then sends the message to the founder by hand (END). The agent never contacts anyone.

LLM calls happen in steps 5, 9, 10 and 11 (Haiku for 5, Sonnet for the rest).

### When data is saved

- Fetcher: saves nothing. Downloaded text is used and dropped.
- Parser: `items` rows, with `status` new.
- Lead Picker: `leads` rows with a reason, and sets `items.status` to picked or skipped. Skipped items stay in `items` so they are not judged again.
- Researcher: fills the lead's own row: `website`, `facts` (the claim, the exact quote, the source URL and the date), `contacts` (kind, exact value, company or person, the page it came from), and sets the lead's `status` from `new` to `researched`. The lists are stored as JSON in the `leads` table.
- Writer and Checker: the final draft and the Checker's problems on the lead (`draft`, `problems`), with status `drafted` if it passed or `flagged` if it failed after the rewrite. The Checker lives in the writer stage (`writer/check`) because it only ever runs inside the write, check, rewrite loop; it is still a separate model call with its own prompt and model.
- Report: each drafted or flagged lead is sent to Telegram as one card, after one summary message, then marked `reported` so it is never sent twice. Lead statuses so far: new, researched, drafted, flagged, reported. Later statuses (sent, replied, closed) are set only by the user.

## 4. Components

| # | Component | Type | What it does | What can go wrong | How it is evaluated |
|---|---|---|---|---|---|
| 1 | Fetcher and Parser | code | Downloads configured feeds and parses them into a standard Item row (title, link, date, source, summary). | Feed breaks, blocked host, duplicates | Fixtures of saved feeds; dedupe test |
| 2 | Lead Picker | LLM (small) | Decides if an item is real funding news for a company that fits the profile; extracts company name and country | Wrong company, non-news, duplicates of one round | Labeled set of 40 headlines: precision and recall |
| 3 | Researcher | tool-calling LLM loop | Chooses which pages of the company's site to read; records facts (exact quote and URL) and published contacts through tools that code verifies | JS-only sites, thin pages, wrong entity | Hand-checked fact sheets for 10 companies |
| 4 | Profile builder | LLM, runs rarely | Reads the author's site and pasted or exported profile text; writes a "me" file and style notes from 5 to 10 writing samples | Overclaiming skills | Author reads and corrects it once |
| 5 | Writer | LLM (larger) | Drafts a 60 to 80 word message using only the fact sheet and the me file | Invented detail, generic tone | Edit rate by author; style check |
| 6 | Checker | LLM (larger) | Splits the draft into claims, tests each against the fact sheet, returns pass or fail per claim. One retry to the writer. | Misses a wrong claim, rejects a right one | Seeded bad drafts: catch rate and false alarm rate |
| 7 | Report | code | Sends a summary and one plain-text card per drafted or flagged lead to Telegram, then marks the lead reported | Bot setup, message length | Tests with a fake Telegram |
| 8 | Local store | SQLite plus files | items, leads, facts, drafts, checks, status | Schema churn | Tests on state transitions |
| 9 | Capture | code | Accepts pasted or saved text (LinkedIn, X, anything) and turns it into facts the same way | User pastes wrong thing | Manual |

Lead status: new, drafted, approved, sent, replied, closed. Follow-up = sent more than N days ago with no reply. The user sets status; the agent never learns it from anywhere else.

## 5. Source model

Each source is an adapter with one method returning Items. Config chooses which run.

| Adapter | Week 1 |
|---|---|
| RSS or Atom | built |
| Company pages (single URL) | built |
| Capture (paste or file) | built, minimal |
| Public forum APIs (Hacker News, Reddit) | slot only |
| Sitemap, listing page | slot only |
| Per-user generated recipes | phase 2 |
| Automated LinkedIn or X | not planned; would be opt-in at the user's risk |

Week-1 feeds: Wamda, TechCrunch, Flat6Labs, Misk. Google News was dropped because its robots.txt disallows our user agent. See 01-research/01_sources.md.

## 6. Data flow

fetch -> parse -> items -> lead picker -> leads -> researcher (facts stored with exact quotes) -> write -> check -> (retry once) -> report (Telegram cards) -> user marks status.
Every stage reads saved data, never the network, except Fetch and Research. Any stage can re-run alone.

## 7. Evals and the case study

Case study numbers, all measured, none promised in advance:
- Minutes per lead before and after.
- Drafts that needed edits, and what kind.
- Facts the checker flagged as wrong, and how many of those it should have caught (seeded test).
- Find precision and recall on a labeled set.
- Cost per run and per lead (token counts logged per call).
- Known failures section: sites unreadable, wrong companies, checker misses.

## 8. Models

Small model (claude-haiku-5-5) for the Lead Picker. claude-sonnet-5-5 for Research extraction, Writer and Checker. No agent framework: plain Python 3.12, uv, Anthropic SDK, httpx, feedparser, trafilatura, pydantic, sqlite3, pytest.

## 9. Risks

- Checker looks smart but is wrong: validate it against seeded bad drafts before trusting any number.
- Source blocking or terms: read terms for Wamda, Zawya, Flat6Labs before going public.
- Competitor overlap: one candidate company may sit near the author's employer's space. Keep any such company out of the sample set and do not use employer ideas.
- Privacy: store only what the company or person published publicly, with the page it came from. No guessed emails, no bought lists, no scraping of social sites.
- Scope creep from "multipurpose": keep the profile in config, build one profile.

## 10. One-week scope (about 15 hours)

Order matters; later items are cut first.
1. Store, fetcher with robots check, RSS adapter, Parser.
2. Lead Picker with a small labeled set.
3. Research (company site only) and fact sheets.
4. Writer and Checker with the retry loop and the seeded-error eval.
5. Report: Telegram cards, then status commands (`agent mark`).
6. Profile builder.
7. Telegram delivery with buttons (stretch).
8. README, case study, LOG.md.

## 11. Definition of done

- 10 real leads run through end to end, each with a draft the author would actually send after review.
- Every claim in a shipped draft traces to an exact quote from a company page.
- Case study numbers are real and the failures are listed.
- README is honest about scope: RSS and company pages shipped, the rest are slots.
- No secrets or private founder details in the repo.

## 12. Open items

- Telegram button set: assumed approve, edit, skip, copy-and-mark-sent.
- Terms of service review for sources.
- Final repo name and public README wording.
