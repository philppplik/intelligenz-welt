# IndexNow on Intelligenz Welt

GitHub Pages creates the IndexNow manifest from the final deployed HTML and
both editorial sitemaps. It includes canonical, indexable German and English
articles, not utilities, external news links, aliases, or unlisted pages.
It also includes three core pages (the German homepage, the English
homepage, and the English newsletter page), submitted once per
`CORE_REVISION` in `tools/indexnow.py` rather than on every deploy, because
their HTML changes constantly with article lists and counters. Bump
`CORE_REVISION` after a redesign or another material change to resubmit
them exactly once; accepted submissions are recorded in the state file
under `core:/`, `core:/en/`, and `core:/en/newsletter/`.
Each manifest entry carries the article revision from that build. The
first migration includes revisions from 14 December 2026 onward; it is not an
archive-wide resubmission. Older articles already tracked retain their state.

The Pages job publishes the verification file from `INDEXNOW_KEY`. Once the
corresponding Pages deployment succeeds, the notify step waits until that file
can be read at the public HTTPS address. Only HTTP 200/202 submissions advance
`data/indexnow-state.json`; failures, including rate limiting, leave URLs
eligible for retry. State persistence uses the latest main branch and never
overwrites a newer accepted revision. No key is required to build without
notifications.

An accepted submission is not proof of indexing. Google does not use this
workflow: the XML sitemaps, ordinary HTML links, and Google Search Console
are maintained separately.
