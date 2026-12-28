# Site search on Intelligenz Welt

`/suche/` is a client-side search. There is no search service, no third-party script and no tracking:
`tools/search.py` writes `search-index.json` at build time, `tools/search.js` loads it in the browser and
filters it there. The page is `noindex,follow` because it adds nothing to Google.

## Where the index comes from

`tools/search.py` runs as the **last** step of `site/build.py`, after every renderer and post-pass, and
collects documents from:

| Source | Type (`ty`) | Notes |
| --- | --- | --- |
| `content/articles/*.json` | `artikel` | editorial articles and person portraits, full text capped at 6000 chars |
| `content/portraits.json` + `content/portrait-additions/*.json` | `unternehmen`, `modell` | reviewed company and model portraits, with logo asset (`lg`), initials (`ini`) and, for models, the company name (`co`) |
| `content/iw-directories/*.json` | `tool` | KI-Plattformen and KI-Analysen/Benchmarks profiles |
| KI-Wissen (`tools/iw_local.py`, `iw_reach.py`, `iw_platform.py`) | `wissen`, `tool` | guides, pillars, calculators, KI-Labor landing pages |
| `data/ai_archive.json` | `news` | latest 300 KI-Pulse headlines, external links (`ext: 1`) |
| the static pages in `tools/search.py` (`PAGES`) | `seite`, `modell`, `artikel`, `tool` | archive, radar, article overview, Tagesausgabe, About |
| **catch-all:** every other built page in `out/` | mapped from the URL | see below |

The catch-all is what keeps the search global without maintenance: any page the build produces that no
source above covers is indexed from its own HTML (`<title>`, meta description, visible text capped at
1400 chars, header/footer/nav/script stripped). A new page type becomes searchable without touching
`tools/search.py`. Skipped on purpose: `/en/` (English edition), `/suche/`, `noindex` pages, meta-refresh
redirect stubs, and the build directories `content`, `tools`, `site`, `authorpage`, `assets`.

Documents are deduplicated by URL; the first source wins, so the catch-all never overwrites the richer
record of an article or portrait.

## Document shape

```json
{"t": "OpenAI", "u": "/unternehmen/openai/", "ty": "unternehmen", "k": "Unternehmen",
 "d": "Entwickelt KI-Modelle …", "g": "keywords", "x": "full text", "ts": 0, "dt": "19.10.2026",
 "lg": "openai.svg", "ini": "OA", "co": "OpenAI"}
```

`ty` is the filter key used by the chips on `/suche/`; the list of types and their labels ships in the
same file (`types`). Add a type there and in `TYPES` in `tools/search.py`, and the chips follow.

## Ranking in the browser

`tools/search.js` scores per token: title 10, keywords/label 6, body 3, plus a compact (punctuation-free)
match at a lower weight, 0.34 for every additional token. Exact and prefix title matches get a bonus so a
portrait named like the query ("OpenAI") lands on top of articles that merely mention it. Umlauts are
folded (ä→ae), and one-character typos are corrected against the index vocabulary. Ties are ordered by
date, newest first. Results are capped at 60 per query and can be filtered by type; the chips show the
number of hits per type for the current query.

## Tests

`python3 tests/test_search.py` builds an index into a temp directory and checks the contract: every
document has a type, URLs are unique, company and model cards carry logo and company name, the catch-all
picks up an unknown page without its chrome, `noindex`/redirect/English pages stay out, and the index
build still runs last in `site/build.py`.
