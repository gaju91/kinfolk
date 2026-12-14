<p align="center"><img src="assets/logo.svg" alt="Kinfolk" width="560"></p>

# Kinfolk

Kinfolk is a configurable networking agent: describe who you want to meet and where to look; it finds targets from public sources, researches them, drafts a message and fact-checks it.

**Status: the pipeline runs end to end.** One command reads the news, picks leads, researches each company's site, writes and checks a message, and sends you a card on Telegram. Every step that calls a model has an eval. First use is Saudi and UAE startup founders, as a one-week proof-of-work project.

![Kinfolk pipeline, from the run script to Telegram](docs/02-design/architecture.svg)

*Open [the diagram](docs/02-design/architecture.svg) directly in a browser to hover and click each node for details.*

## What you get

One card per lead on your phone. Tap the message to copy it, then send it yourself.

<p align="center">
  <img src="docs/images/telegram-cards-1.webp" alt="Kinfolk cards in Telegram: a ready one for Ziina and a flagged one for CredibleX, with a table of links" width="380">
  <img src="docs/images/telegram-cards-2.webp" alt="Kinfolk cards in Telegram: the message for each lead in a block you tap to copy" width="380">
</p>

- 🟢 **Ready:** every sentence passed the Checker.
- 🟠 **Flagged:** the Checker found a problem after one rewrite. The **Fix** row says what to change before you send it.
- **Where, News, Site, Reach:** the country, the funding article, the company's site, and the contacts it publishes itself. Every row is a link.

## How it works

One run goes left to right:

1. **Sources** download four RSS feeds and save the new items.
2. **Lead Picker** (Haiku) keeps real funding news about startups in the target countries.
3. **Find website** finds each company's official site and checks it matches the news.
4. **Researcher** (Haiku, calling tools) reads a few pages of that site. It saves a fact only if its exact quote is on the page, and a contact only if the company published it.
5. **Writer** (Sonnet) drafts 50 to 100 words from those facts, your profile and your writing style. Each sentence names its sources.
6. **Checker** (Sonnet) tests every sentence against the exact quotes it cites. A failed draft is rewritten once, then flagged.
7. **Report** sends the cards to Telegram, once per lead.

The agent never contacts anyone. You review and send every message by hand.

## Setup

You need a Mac or Linux machine, [uv](https://docs.astral.sh/uv/), an Anthropic API key, and Telegram on your phone.

**1. Install**

```bash
git clone https://github.com/gaju91/kinfolk.git
```

```bash
cd kinfolk && uv sync
```

**2. Settings**

```bash
cp .env.example .env
```

Every setting is explained in [`.env.example`](.env.example). The ones you must fill in:

| Setting | What it is | Where to get it |
|---|---|---|
| `ANTHROPIC_API_KEY` or `KINFOLK_LLM_API_KEY` | Your model provider's API key | [console.anthropic.com](https://console.anthropic.com) |
| `KINFOLK_TELEGRAM_TOKEN` | Your bot's token | Telegram, from @BotFather (step 3) |
| `KINFOLK_TELEGRAM_CHAT_ID` | Where the bot sends cards | `scripts/telegram_chat_id.py` (step 3) |

The models are settings too (`KINFOLK_PICKER_MODEL` and the rest), written as `provider/model`, so another provider works by changing them and the key.

**3. Telegram bot**

1. In Telegram, open **@BotFather** (blue check mark), send `/newbot`, and choose a name and a username ending in `bot`.
2. BotFather replies with a token. Paste it into `.env` as `KINFOLK_TELEGRAM_TOKEN`. Keep it out of screenshots and chats: anyone with it controls your bot. If it leaks, send `/revoke` to BotFather for a new one.
3. Open your bot (the `t.me/...` link BotFather gives you), tap **Start** and send any message.
4. Find your chat id and put it in `.env` as `KINFOLK_TELEGRAM_CHAT_ID`:

```bash
uv run python scripts/telegram_chat_id.py
```

Without both Telegram settings the run still works; it just prints that no cards were sent.

**4. Your profile**

The Writer drafts in your voice from two files in `profile/`, which is git-ignored so your details never reach the repo:

- `profile/me.md`: what you have done, one point per line, each with the exact line it came from (your LinkedIn export, your notes). The Writer can only claim what is here.
- `profile/style.md`: how you write: tone, sentence length, words to avoid.

See [`evals/fixtures/sender.md`](evals/fixtures/sender.md) and [`evals/fixtures/style.md`](evals/fixtures/style.md) for the format, with a made-up sender.

**5. Sources (optional)**

The feeds are in [`src/kinfolk/config/sources/sources.yml`](src/kinfolk/config/sources/sources.yml). Add or remove RSS feeds there.

## Run

```bash
uv run python scripts/run.py
```

A run takes about three minutes. A real one: 83 news items, 14 leads, 10 researched sites, 10 cards (9 ready, 1 flagged). Leads are kept in `data/kinfolk.db`, so each run only works on news it hasn't seen, and no card is sent twice.

If the database schema changes, delete the old one first: `rm data/kinfolk.db`.

## Run it every day on a Mac

macOS runs scheduled jobs with launchd. Unlike cron, it runs a missed job when the Mac wakes. Save this as `~/Library/LaunchAgents/com.kinfolk.daily.plist`, with your own paths (`which uv` gives the first one):

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>com.kinfolk.daily</string>
  <key>ProgramArguments</key>
  <array>
    <string>/Users/you/.local/bin/uv</string>
    <string>run</string><string>python</string><string>scripts/run.py</string>
  </array>
  <key>WorkingDirectory</key><string>/Users/you/kinfolk</string>
  <key>StartCalendarInterval</key>
  <dict><key>Hour</key><integer>9</integer><key>Minute</key><integer>0</integer></dict>
  <key>StandardOutPath</key><string>/Users/you/kinfolk/data/run.log</string>
  <key>StandardErrorPath</key><string>/Users/you/kinfolk/data/run.log</string>
</dict>
</plist>
```

Turn it on:

```bash
launchctl load ~/Library/LaunchAgents/com.kinfolk.daily.plist
```

Turn it off with `launchctl unload` on the same file. Each run uses API credit.

## Evals

Each step that calls a model has a labelled set and a score, run against frozen fixtures so results don't depend on today's news or a real person's profile:

| Eval | Command | Last result |
|---|---|---|
| Lead Picker | `uv run python -m evals.lead_picker.run` | 10 labelled feed items, yes or no |
| Researcher | `uv run python -m evals.researcher.run` | 10 of 11 sites right, 0 wrong; 8 of 12 must-find facts |
| Checker | `uv run python -m evals.checker.run` | caught 12 of 12 bad sentences, 0 false alarms in 10 |
| Writer | `uv run python -m evals.writer.run` | 4 of 4 pass after one rewrite, every rule kept |

The unit tests run with `uv run pytest`.

## Rules

- Public web only, read only, no logins. Respects robots.txt, honest user agent, a few requests per site. Pages are read once and dropped; only exact quotes are kept.
- No LinkedIn or X automation. Those enter only by pasting text.
- Every claim in a draft must trace to an exact quote on a company page.
- Contacts are only the ones a company published itself, never guessed.

## Stack

Python 3.12, uv, LiteLLM (Haiku for picking and research, Sonnet for writing and checking), httpx, feedparser, pydantic, SQLite, pytest. No agent framework.

## Structure

```
kinfolk/
├── scripts/
│   ├── run.py                # runs the stages in order; the only code that reads .env
│   └── telegram_chat_id.py   # prints the chat ids that messaged your bot
├── src/kinfolk/
│   ├── config/               # env settings and the list of sources
│   ├── contracts/            # shared data shapes: items, leads, facts, drafts, checks
│   ├── lib/                  # tools that know nothing about the pipeline
│   │   ├── db/               # SQLite: migrations and repositories
│   │   ├── http/             # fetcher: honest user agent, robots.txt
│   │   ├── html/             # page text and links
│   │   ├── llm/              # the single place that calls a model
│   │   └── telegram/         # Bot API client
│   └── stages/               # one folder per step in the diagram
│       ├── sources/          # download and parse feeds
│       ├── picker/           # Lead Picker
│       ├── researcher/       # find the website, then the research agent
│       ├── writer/           # message, check and the write-check loop
│       └── report/           # Telegram cards
├── evals/                    # labelled sets, scoring and frozen fixtures
├── profile/                  # git-ignored: your me.md and style.md
├── data/                     # git-ignored: the SQLite database
└── docs/   assets/
```

Rules the layout enforces:

- A stage can use `lib/`, `config/` and `contracts/`. It never imports another stage's internals.
- `contracts/` holds data shapes only: no logic and no I/O.
- Anything that touches the network, the database or the LLM goes through `lib/`.
- A stage's root holds the stage function and its test; its pieces go in subfolders with an `__init__.py` front door.
- Tests live next to the code they test, and only for logic that can fail quietly.
- Behavior comes from config and your profile. The code does not mention Saudi, founders or funding.
- `evals/` depends on `src/`, never the other way round.

## Docs

- [Sources](docs/01-research/01_sources.md): the four feeds and what was skipped or parked, and why
- [Design](docs/02-design/01_design.md): components, data flow, evals, one-week scope
- [Responsibilities](docs/02-design/02_responsibilities.md): what each step owns

## License

MIT — see [LICENSE](LICENSE).
