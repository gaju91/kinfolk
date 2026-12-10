# Data Sources

Probed 2026-12-10 with plain GET requests (robots.txt, homepage, common feed paths). Status codes only; terms of service not yet read. Re-check before relying on any of these.

## Use (week 1: five feed sources only)

| Source | What it gives | Access | Notes |
|---|---|---|---|
| Wamda | MENA funding stories | /feed (200); robots allows articles, blocks /search and /api | Primary finder source. Feed titles did not parse in my quick check; needs a proper XML parse. |
| Google News RSS search | Funding headlines across many outlets | news.google.com/rss/search?q=... (200) | Best broad net. Returns headline and link only; fetch the original article for text. Query e.g. "Saudi startup raises seed when:30d". |
| TechCrunch | Larger regional rounds | /feed (200); robots blocks /search only | Fewer rounds, more noise. |
| Flat6Labs | Riyadh/Cairo cohort and demo-day news | /feed (200) | Good for early-stage companies. |
| Misk | Programs and cohorts | /feed (200) | Lower volume. |

## Parked (reachable but no feed found; revisit after week 1)

| Source | Why parked |
|---|---|
| Zawya | Reachable, permissive robots, but no feed at /feed, /rss, /rss.xml or /feed.xml. Other feed addresses not checked. |
| Sanabil, STV | Static investor portfolio pages, no feed. |

## Skip

| Source | Why |
|---|---|
| MAGNiTT | 403 on homepage; paywalled data |
| MENAbytes | 403 including robots.txt |
| Arabian Business | 403 |
| AGBI | 405 on homepage |
| Hub71 | 403 |
| Wa'ed, in5 | Unreachable at probe time (retry later) |
| Crunchbase | Paid data, against read-only-public rule |
| LinkedIn | Out of scope by hard constraint |

## Per-company pages (researcher input)

Company website, blog, careers page, press page, and the original funding article. Fetched only if robots.txt allows.

## Rules for the fetcher

- Respect robots.txt per host. Identify with an honest User-Agent.
- Rate limit, cache every page to disk, never refetch within a run.
- Store the URL and fetch time with every claim's source text.
- Public company info only. No founder personal details.

## Open questions

- Read terms of service for Wamda, Zawya, Flat6Labs before the repo goes public.
- Whether to keep Google News RSS (aggregator terms) or fall back to Wamda plus portfolio pages only.
