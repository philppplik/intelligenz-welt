#!/usr/bin/env python3
"""Intelligenz Welt site search index (post-build step, last call in site/build.py).

Writes <out>/search-index.json for the client-side search on /suche/ (no external service, no dependencies).
The index covers the whole site, not just articles:
  - content/articles/*.json (editorial articles, person portraits included)
  - the reviewed portraits in content/portraits.json + content/portrait-additions (companies, models),
    with their logo asset and initials so the results render as cards
  - content/iw-directories (tool and benchmark profiles), KI-Wissen guides and calculators, the KI-Labor
  - data/ai_archive.json (KI-Pulse headlines, latest 300, external links)
  - the main static pages
  - catch-all: every other indexable page the build produced (future page types are searchable without code)
Every document carries a type key ('ty') so the search page can filter by content type.
Stdlib only.
Usage: python3 tools/search.py <out-dir>
"""
import sys, os, re, json, glob, html, datetime

BASE = 'https://intelligenz-welt.de'
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SECTIONS = {'news': 'News', 'trends': 'Trends', 'tools': 'Tools', 'modelle': 'Modelle', 'analyse': 'Analyse', 'praxis': 'Praxis'}
MAX_BODY = 6000
MAX_PAGE_BODY = 1400
NEWS_LIMIT = 2000  # the whole KI-Pulse archive (data/ai_archive.json)
# Order is the order of the filter chips on /suche/.
TYPES = [('alle', 'Alle'), ('artikel', 'Artikel'), ('news', 'KI-News'), ('modell', 'KI-Modelle'),
         ('unternehmen', 'Unternehmen'), ('tool', 'Tools'), ('wissen', 'Wissen'), ('seite', 'Seiten')]
TYPE_LABEL = dict(TYPES)
# Top-level build directories that are not site pages.
SKIP_TOP = {'content', 'tools', 'site', 'authorpage', 'assets', 'en'}

def clean_inline(t):
    t = re.sub(r'\[\^(\d+)\]', r'[\1]', t or '')
    t = re.sub(r'\[([^\]]+)\]\((https?://[^)\s]+|/[^)\s]*)\)', r'\1', t)
    return re.sub(r'[*_`]', '', t)

def strip_tags(s):
    return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s or ''))).strip()

def de_date(iso):
    try:
        return datetime.datetime.fromisoformat(iso).strftime('%d.%m.%Y')
    except Exception:
        return (iso or '')[:10]

def epoch(iso):
    try:
        return int(datetime.datetime.fromisoformat(iso).timestamp())
    except Exception:
        return 0

def doc(t, u, ty, d='', g='', x='', ts=0, dt='', k='', **extra):
    """One search document. ty is the filter key, k the visible label."""
    o = {'t': t, 'u': u, 'ty': ty, 'k': k or TYPE_LABEL.get(ty, ''), 'd': d, 'g': g, 'x': x, 'ts': ts, 'dt': dt}
    o.update(extra)
    return o

def article_text(a):
    parts = list(a.get('key_takeaways', []))
    for b in a.get('body', []):
        if b.get('x'): parts.append(b['x'])
        parts.extend(b.get('items', []) or [])
        for r in b.get('rows', []) or []: parts.extend(str(c) for c in r)
    for q in a.get('faq', []) or []: parts += [q.get('q', ''), q.get('a', '')]
    return clean_inline(' '.join(parts))[:MAX_BODY]

def editorial_docs(now):
    docs = []
    for p in sorted(glob.glob(os.path.join(ROOT, 'content/articles/*.json'))):
        try:
            a = json.load(open(p, encoding='utf-8'))
        except Exception:
            continue
        pub = epoch(a.get('published', ''))
        if pub and pub > now: continue  # scheduled article, not built
        docs.append(doc(a['title'], '/artikel/%s/' % a['slug'], 'artikel', a.get('dek', ''),
                        ' '.join(a.get('tags', [])), article_text(a), pub, de_date(a.get('published', '')),
                        k=SECTIONS.get(a.get('section', ''), a.get('section', '')), cat=a.get('section', '')))
    return docs

def legacy_docs():
    # categories/dates of the legacy analyses live in the ART list of site/build.py (single source)
    src = open(os.path.join(ROOT, 'site/build.py'), encoding='utf-8').read()
    meta = {s: (c, d) for s, c, d in re.findall(r"\('([a-z0-9-]+)',\s*'([^']+)',\s*'([0-9-]+)'\)", src)}
    docs = []
    for p in sorted(glob.glob(os.path.join(ROOT, 'site/src/artikel_*.html'))):
        slug = os.path.basename(p)[len('artikel_'):-len('.html')]
        h = open(p, encoding='utf-8').read()
        m = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
        if not m: continue
        title = strip_tags(m.group(1))
        ll = re.search(r'class="lead-text">(.*?)</div>', h, re.S)
        art = re.search(r'<article>(.*?)</article>', h, re.S)
        cat, date = meta.get(slug, ('Analyse', ''))
        docs.append(doc(title, '/artikel/%s/' % slug, 'artikel', strip_tags(ll.group(1))[:220] if ll else '', '',
                        strip_tags(art.group(1))[:MAX_BODY] if art else '',
                        epoch(date + 'T09:00:00+01:00') if date else 0, de_date(date), k=cat))
    return docs

def portrait_text(x):
    """Body text of a portrait entry: everything a reader could search for."""
    parts = [x.get('detail', ''), x.get('limits', ''), x.get('access', ''), x.get('license', ''),
             x.get('metric', '')]
    parts += [f.get('value', '') for f in x.get('facts', []) or []]
    rich = x.get('rich') or {}
    parts += [rich.get('eyebrow', ''), rich.get('headline', ''), rich.get('intro', '')]
    for sec in rich.get('sections', []) or []:
        if isinstance(sec, (list, tuple)) and len(sec) >= 2:
            parts += [str(sec[0]), str(sec[1])]
    for key in ('faq', 'offerings'):
        for q in rich.get(key, []) or []:
            if isinstance(q, (list, tuple)) and len(q) >= 2: parts += [str(q[0]), str(q[1])]
    parts += [str(c) for c in rich.get('checks', []) or []]
    rich_model = x.get('rich_model') or {}
    parts += [rich_model.get('answer', '')]
    for q in rich_model.get('faq', []) or []:
        if isinstance(q, (list, tuple)) and len(q) >= 2: parts += [str(q[0]), str(q[1])]
    return clean_inline(' '.join(p for p in parts if p))[:MAX_BODY]

def portrait_docs():
    """Reviewed company and model portraits as cards: type, logo asset, initials, company name."""
    from portrait_data import load_portraits
    d = load_portraits()
    assets = json.loads((open(os.path.join(ROOT, 'content/portrait-logos/manifest.json'), encoding='utf-8')).read())
    reviewed = d.get('reviewed', '')
    def logo(x):
        asset = assets.get((x.get('logo') or {}).get('asset'))
        return asset['file'] if asset else ''
    companies = {c['slug']: c for c in d['companies']}
    docs = [
        doc('Unternehmen im Portrait', '/unternehmen/', 'unternehmen',
            'KI-Anbieter im Profil: was sie bauen, woher die Angaben stammen und wo die Grenzen liegen.',
            'Verzeichnis Unternehmen Anbieter Firmen', k='Unternehmen'),
        doc('KI-Modelle im Portrait', '/ki-modelle/', 'modell',
            'Konkrete KI-Modelle statt bloßer Produktnamen: Aufgaben, Zugang und Grenzen, mit Quellen.',
            'Verzeichnis KI-Modelle', k='KI-Modelle'),
    ]
    for c in d['companies']:
        docs.append(doc(c['name'], '/unternehmen/%s/' % c['slug'], 'unternehmen', c.get('summary', ''),
                        ' '.join([c['name'], c.get('initials', ''), 'Unternehmen Anbieter Firma']),
                        portrait_text(c), 0, de_date(c.get('checked') or reviewed),
                        lg=logo(c), ini=c.get('initials', '')))
    for m in d['models']:
        co = companies.get(m['company'], {})
        docs.append(doc(m['name'], '/ki-modelle/%s/' % m['slug'], 'modell', m.get('summary', ''),
                        ' '.join([m['name'], co.get('name', ''), m.get('access', ''), 'Modell KI-Modell']),
                        portrait_text(m), 0, de_date(m.get('checked') or reviewed),
                        lg=logo(m), ini=m.get('initials', ''), co=co.get('name', '')))
    return docs

def news_docs():
    try:
        arch = json.load(open(os.path.join(ROOT, 'data/ai_archive.json'), encoding='utf-8'))
    except Exception:
        return []
    docs = []
    for i in arch[:NEWS_LIMIT]:
        if not i.get('title') or not i.get('url'): continue
        docs.append(doc(i['title'], i['url'], 'news', i.get('sum', ''), '', '', int(i.get('ts') or 0),
                        datetime.datetime.fromtimestamp(i['ts']).strftime('%d.%m.%Y') if i.get('ts') else '',
                        k=i.get('src', ''), ext=1))
    return docs

PAGES = [
    ('KI-News: Das Archiv', '/news/', 'Aktuelle Nachrichten zu KI, LLMs und Agenten, automatisch aus öffentlichen Feeds aggregiert.'),
    ('Modell-Radar', '/modelle/', 'Die trendendsten Modelle auf Hugging Face: Likes, Downloads, Aufgabenbereich.'),
    ('Artikel', '/artikel/', 'Alle redaktionellen Artikel von Philipp Paulik mit Quellen und Einordnung.'),
    ('Tagesausgabe als PDF', '/berichte/', 'Die tägliche Ausgabe als PDF: Meldung des Tages, neueste Artikel, KI-Pulse und Impressum.'),
    ('Über uns', '/ueber-uns/', 'Intelligenz Welt ist ein unabhängiges deutschsprachiges KI-Magazin von Philipp Paulik.'),
]

def type_for(url):
    if url.startswith('/artikel/'): return 'artikel'
    if url.startswith(('/ki-modelle/', '/modelle/')): return 'modell'
    if url.startswith('/unternehmen/'): return 'unternehmen'
    if url.startswith(('/tools/', '/ki-plattformen/', '/ki-benchmarks/', '/werkzeuge/', '/ki-chat/')): return 'tool'
    if url.startswith(('/wissen/', '/rubriken/')): return 'wissen'
    return 'seite'

def page_text(h):
    """Visible text of a built page without chrome, scripts and navigation."""
    for pat in (r'<header\b.*?</header>', r'<footer\b.*?</footer>', r'<nav\b.*?</nav>',
                r'<script\b.*?</script>', r'<style\b.*?</style>', r'<noscript\b.*?</noscript>',
                r'<aside\b.*?</aside>'):
        h = re.sub(pat, ' ', h, flags=re.S | re.I)
    return strip_tags(h)[:MAX_PAGE_BODY]

def built_page_docs(out, known):
    """Catch-all: index every remaining indexable page the build produced, so new page types are searchable."""
    docs = []
    for f in sorted(glob.glob(os.path.join(out, '**', 'index.html'), recursive=True)):
        rel = os.path.relpath(f, out).replace(os.sep, '/')
        if rel.split('/')[0] in SKIP_TOP: continue
        url = '/' + rel[:-len('index.html')]
        if url == '/suche/' or url in known: continue
        h = open(f, encoding='utf-8', errors='ignore').read()
        if re.search(r'<meta name="robots" content="[^"]*noindex', h): continue
        if 'http-equiv="refresh"' in h: continue  # redirect stub of a removed page
        tm = re.search(r'<title>(.*?)</title>', h, re.S)
        if not tm: continue
        title = strip_tags(tm.group(1)).replace('| Intelligenz Welt', '').strip()
        dm = re.search(r'<meta name="description" content="([^"]*)"', h)
        body = page_text(h)
        if not title or len(body) < 40: continue
        docs.append(doc(title, url, type_for(url), html.unescape(dm.group(1)) if dm else '', '', body))
        known.add(url)
    return docs

def main():
    out = sys.argv[1]
    now = int(datetime.datetime.now().timestamp())
    docs = editorial_docs(now) + legacy_docs() + portrait_docs() + news_docs()
    docs += [doc(t, u, type_for(u), d) for t, u, d in PAGES]
    from iw_local_fit import TITLE as FIT_TITLE, PATH as FIT_PATH, DESC as FIT_DESC
    docs.append(doc(FIT_TITLE, FIT_PATH, 'tool', FIT_DESC, 'Lokale KI', 'Ollama Speicher Modellpakete'))
    from iw_platform import LAB, LAB_DESC
    docs += [doc(title, url, type_for(url), desc) for title, url, desc in [
        ('KI-Labor', '/ki-chat/', LAB_DESC),
        ('KI-Rubriken', '/rubriken/', 'Modelle, Tools, Startups, Forschung, kreative Praxis und Regulierung.'),
        ('KI-Wissen', '/wissen/', 'Ratgeber zu offenen und kostenlosen KI-Werkzeugen.')]]
    for p in json.loads((LAB / 'pillars.json').read_text(encoding='utf-8')):
        docs.append(doc(p['title'], '/wissen/' + p['slug'] + '/', 'wissen', p['description'], p['label'],
                        ' '.join(t for _, t in p['sections'])[:MAX_BODY]))
    from iw_reach import TITLE, GUIDE, DESC, INTRO
    docs.append(doc(TITLE, GUIDE, 'wissen', DESC, 'Lokale KI',
                    INTRO + ' Modellgrößen Ollama LM Studio GGUF 16 GB Arbeitsspeicher'))
    from iw_local import CLUSTERS, display, link, load_guides
    for key, rows in load_guides().items():
        for row in rows:
            text = ' '.join(text for _, paras in row['sections'] for text in paras)
            docs.append(doc(display(row['title']), link(row['slug']), 'wissen', row['description'],
                            CLUSTERS[key][0], text[:MAX_BODY]))
    for lp in json.loads((LAB / 'landing.json').read_text(encoding='utf-8')):
        docs.append(doc(lp['title'], '/werkzeuge/' + lp['slug'] + '/', 'tool', lp['description'], lp['task'], lp['prompt']))
    from iw_platform_directory import search_docs as directory_search_docs
    for x in directory_search_docs():
        x['ty'] = type_for(x['u'])
        docs.append(x)
    # Deduplicate by URL, first source wins, then add the pages only the build knows about.
    seen, unique = set(), []
    for x in docs:
        if x['u'] in seen: continue
        seen.add(x['u']); unique.append(x)
    known = set(seen)
    pages = built_page_docs(out, known)
    unique += pages
    payload = {'generated': datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
               'types': [{'id': i, 'label': l} for i, l in TYPES],
               'docs': unique}
    with open(os.path.join(out, 'search-index.json'), 'w', encoding='utf-8') as f:
        json.dump(payload, f, ensure_ascii=False, separators=(',', ':'))
    counts = {}
    for x in unique: counts[x['ty']] = counts.get(x['ty'], 0) + 1
    print('search: %d documents indexed (%s), %d pages from the build catch-all'
          % (len(unique), ', '.join('%s %d' % (k, counts[k]) for k in sorted(counts)), len(pages)))

if __name__ == '__main__':
    main()
