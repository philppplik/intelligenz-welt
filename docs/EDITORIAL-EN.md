# Intelligenz Welt: English publishing handoff

For new generated covers, use the [cover art direction](COVER-ART.md) for both editions.

**Scope:** `/en/` only. The German edition, daily PDF, and existing schedule are unchanged. English stories do not translate or replace German stories automatically.

## Live routes after the pipeline is deployed

| Surface | URL |
|---|---|
| English edition | `https://intelligenz-welt.de/en/` |
| English article index | `https://intelligenz-welt.de/en/articles/` |
| One English article | `https://intelligenz-welt.de/en/articles/<slug>/` |
| Existing English RSS | `https://intelligenz-welt.de/en/feed.xml` |
| English sitemap | `https://intelligenz-welt.de/en/sitemap.xml` |
| English news sitemap | `https://intelligenz-welt.de/en/news-sitemap.xml` |

The feed keeps the seven original portrait entries with their existing IDs and dates and adds the newest 60 English articles ahead of them. The English news sitemap includes `news` and `analysis` articles from the last 48 hours. English articles are not added to the German feed, German news sitemap, German search, or the current IndexNow job. Original English articles get a self-canonical, not a fictitious German translation or hreflang pair.

## Prepare a story

1. Look at the English index/feed and the repo's `content/en/articles/` before choosing a story. Check the primary sources and confirm names, access, dates and claims. Make the English copy independent; label claims and limits. Do not put English files in `content/articles/`.
2. Add `content/en/articles/<slug>.json` and `content/en/images/<slug>.jpg` together. `<slug>` is lowercase ASCII kebab case. Keep it stable after release. Hero is a 1600×900 JPEG no larger than 350 KB. An optional `<slug>-800.jpg` must be 800×450. Add an accurate English `alt` and `caption`. Use an original graphic or an image with checked reuse terms. For an AI-generated graphic set `ai_generated: true`; an illustrative cover needs no label. A photorealistic AI image additionally gets **AI-generated / KI-generiert** on the pixels and `"photoreal": true`. Never invent a credit.
3. Use the actual editorial time including a timezone offset. The renderer leaves a future-dated article out of pages, assets and feed until a later existing build. Do not make a second push just to force a timestamp or create a new schedule. On a correction keep the slug and published time, bump `modified`, and note substantive corrections in the text.
4. Validate from the repo root:

   ```sh
   python3 tools/en_articles.py
   python3 -m unittest discover -s tests -p test_en_articles.py -v
   ```

   For a local preview run the normal site build from `site/` with existing saved data and Chrome; keep its `site/out/` private. It can contain ungated daily report files. Never publish that tree by hand or put a test story or test image in the production input paths. The integration tests generate their synthetic fixture only in a temporary directory.
5. With existing approved GitHub access, make one branch and open a pull request against `main` with the matched article and image files. If there is no write access, hand the files or a patch to Philipp or the existing publisher. Do not use a shared token, request secrets in chat, change settings, or give yourself access. The read-only English PR check rejects invalid input. Do not merge a failed check. An approved maintainer merges once the change is reviewed. If malformed English input still reaches main, production omits that item and writes the filename and reason to the build log; valid English items and the German edition still build. If it was a malformed edit to an already live article, that specific item can disappear until fixed. This is not a bypass of the existing production PDF gate. Coordinate with other IW publishers: a new `main` push can cancel an older Pages run.
6. After the production build succeeds, verify the live title, hero, visible author and date, canonical, numbered source links and their returns, RSS item, and sitemap. For `news`/`analysis` confirm the English news sitemap too. Also check that the article did not enter `/feed.xml` or `/artikel/`. If deployment fails, inspect the build and fix the branch; do not immediately re-dispatch or report the article live.

## JSON shape (replace every example value)

```json
{
  "slug": "short-english-slug",
  "lang": "en",
  "type": "news",
  "title": "An accurate English headline",
  "dek": "A brief English summary with enough detail to explain what changed and why it matters.",
  "published": "2026-12-14T19:30:00+01:00",
  "modified": "2026-12-14T19:30:00+01:00",
  "author": "philipp-paulik",
  "tags": ["Relevant topic"],
  "key_takeaways": ["First checked point. [1]", "Second checked point. [2]", "Limit or consequence."],
  "hero": {"alt": "Describe the image", "caption": "Describe the original graphic.", "ai_generated": false, "credit": "Intelligenz Welt"},
  "body": [{"t": "p", "x": "Explain the verified development. [1][2]"}],
  "faq": [{"q": "What is confirmed?", "a": "Answer from the source. [1]"}],
  "sources": [
    {"title": "Primary source", "publisher": "Publisher", "url": "https://example.com/", "accessed": "2026-12-14"},
    {"title": "Second source", "publisher": "Publisher", "url": "https://example.org/", "accessed": "2026-12-14"}
  ]
}
```

Allowed `type`: `news`, `analysis`, `explainer`. Title max 110 characters; `dek` 60–300. At least three takeaways and two distinct HTTPS sources. `faq` is optional. Body blocks: `p`, `h2`, `h3`, `blockquote`, `callout`, `code` (all use `x`), `ul`/`ol` (`items`), and `quote` (`x`, optional `cite` and HTTPS `url`). Include numbered `[1]` citations in the copy; readers can jump back from the sources. For a licensed photo use the existing `credit_author`, `credit_license`, `credit_license_url`, `credit_source`, `credit_source_url`, and optional `credit_date` fields in `hero`. The public byline is the site's established editorial byline. Do not substitute a new byline or grant anyone new publishing access without approval.
