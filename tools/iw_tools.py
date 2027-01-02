#!/usr/bin/env python3
"""Intelligenz Tools: KI-Tool-Sparte von Intelligenz Welt.

Erzeugt /tools/ als eigenen Hub mit sechs Rubrik-Silos, Pillar-Ratgebern,
Feeds und eigenem Header/Footer nur auf /tools/-Seiten. Der bisherige
Portrait-Hub (iw_tools_hub) bleibt als Verzeichnis unter /tools/verzeichnis/
erreichbar. Tools-Artikel rendert tools/articles.py (Sections tools-*,
URLs /tools/<rubrik>/<slug>/); hier werden sie nur gelistet.
Idempotent, stdlib only.
"""
import datetime
import email.utils
import html
import json
import shutil
from pathlib import Path

from iw_technik import CSS, E, render_blocks

ROOT = Path(__file__).resolve().parent.parent

RUBRICS = [
    ('tools-chatbots-text', 'chatbots-text', 'Chatbots und Text',
     'ChatGPT, Claude, Gemini und ihre Alternativen: Schreiben, Zusammenfassen, Übersetzen und Recherchieren mit klaren Preis- und Gratis-Angaben.',
     ['ChatGPT Alternativen kostenlos', 'Beste KI für Textzusammenfassung', 'KI-Chatbot ohne Anmeldung']),
    ('tools-bild-design', 'bild-design', 'Bild und Design',
     'Bildgeneratoren, Logo-Tools und Bildbearbeitung im Vergleich: Qualität, Preise, Gratis-Tarife und Nutzungsrechte.',
     ['Midjourney Alternative kostenlos', 'KI-Bildgenerator ohne Wasserzeichen', 'Produktfotos mit KI erstellen']),
    ('tools-video-audio', 'video-audio', 'Video und Audio',
     'Video-KIs, Musik-Generatoren, Stimmen und Transkription: was die Tools können, was sie kosten und wo ihre Grenzen liegen.',
     ['Sora Alternativen im Vergleich', 'KI-Musik-Generator deutsch', 'Video automatisch untertiteln']),
    ('tools-arbeit-produktivitaet', 'arbeit-produktivitaet', 'Arbeit und Produktivität',
     'KI für Office, Meetings, Notizen, Marketing und Studium: Workflows, die Zeit sparen, ohne Abo-Falle.',
     ['KI-Tools für Marketing', 'KI-Tools für Studenten', 'Meeting-Protokoll automatisch erstellen']),
    ('tools-code-web', 'code-web', 'Code und Web',
     'Coding-Assistenten, Website-Baukästen und No-Code-KI: vom ersten Prompt zur lauffähigen Seite.',
     ['Bester KI-Coding-Assistent', 'Website mit KI erstellen', 'App ohne Programmieren bauen']),
    ('tools-kostenlos-open-source', 'kostenlos-open-source', 'Kostenlos und Open Source',
     'Gratis-Tarife ehrlich geprüft, lokale Modelle und Open-Source-Alternativen ohne versteckte Kosten.',
     ['KI-Tools kostenlos ohne Anmeldung', 'Lokale KI auf dem eigenen PC', 'Open-Source-Alternativen zu ChatGPT']),
]
SECTION_RUBRIC = {s: r for s, r, *_ in RUBRICS}
RUBRIC_LABEL = {s: l for s, _r, l, *_ in RUBRICS}


def load_tools_articles(root=ROOT):
    arts = []
    d = Path(root) / 'content' / 'articles'
    if d.is_dir():
        for f in sorted(d.glob('*.json')):
            try:
                a = json.loads(f.read_text(encoding='utf-8'))
            except Exception:
                continue
            if a.get('section') in SECTION_RUBRIC:
                a['_slug'] = f.stem
                arts.append(a)
    arts.sort(key=lambda a: a.get('published', ''), reverse=True)
    return arts


def article_path(a):
    return '/tools/%s/%s/' % (SECTION_RUBRIC[a['section']], a['_slug'])


def tools_org(base):
    return {'@type': 'Organization', '@id': base + '/tools/#org', 'name': 'Intelligenz Tools',
            'url': base + '/tools/', 'parentOrganization': {'@type': 'Organization', 'name': 'Intelligenz Welt', 'url': base + '/'}}


def load_pillars(root):
    d = Path(root) / 'content' / 'tools-pillars'
    out = []
    if d.is_dir():
        for f in sorted(d.glob('*.json')):
            try:
                out.append(json.loads(f.read_text(encoding='utf-8')))
            except Exception as e:
                print('iw_tools: pillar %s skipped: %s' % (f.name, e))
    return out


def pillar_cards(pillars, rubric_slug=None):
    sel = [x for x in pillars if rubric_slug is None or x.get('rubric_slug') == rubric_slug]
    if not sel:
        return ''
    cards = ''.join(
        '<a class="it-acard" href="/tools/%s/"><img src="/assets/editorial/tools-pillars/%s" width="800" height="450" alt="%s" loading="lazy" decoding="async">'
        '<div class="cb"><span class="it-tag">Ratgeber</span><h3>%s</h3><p>%s</p></div></a>'
        % (x['slug'], E(x['sections'][0]['image']['file'].replace('.jpg', '-800.jpg')),
           E(x['sections'][0]['image']['alt']), E(x['title']), E(x['dek'])) for x in sel)
    return '<div class="it-cards">%s</div>' % cards


def article_list(arts):
    if not arts:
        return '<p>Die ersten Artikel dieser Rubrik erscheinen in Kürze.</p>'
    cards = ''
    for a in arts[:12]:
        hero = a.get('hero') or {}
        img = ''
        if hero.get('file'):
            img = ('<img src="/assets/editorial/%s" width="800" height="450" alt="%s" loading="lazy" decoding="async">'
                   % (E(hero['file'].replace('.jpg', '-800.jpg')), E(hero.get('alt', a['title']))))
        cards += ('<a class="it-acard" href="%s">%s<div class="cb"><span class="it-tag">%s</span><h3>%s</h3><p>%s</p></div></a>'
                  % (article_path(a), img, E(RUBRIC_LABEL.get(a['section'], 'Tools')), E(a['title']), E(a.get('dek', ''))))
    return '<div class="it-cards">%s</div>' % cards


def rubric_cards():
    return '<div class="it-grid">' + ''.join(
        '<section class="it-card"><h2><a href="/tools/%s/">%s</a></h2><p>%s</p><ul>%s</ul></section>'
        % (slug, E(label), E(desc), ''.join('<li>%s</li>' % E(t) for t in topics))
        for _s, slug, label, desc, topics in RUBRICS) + '</div>'


def hub_body(arts, pillars):
    return (CSS + '<main class="w"><div class="hero">'
            '<h1>KI-Tools finden, vergleichen, richtig nutzen</h1>'
            '<p>Vergleiche, Alternativen und Anleitungen mit Preisstand und Quellen, '
            'statt News über das nächste Modell. Für Text, Bild, Video, Arbeit und Code.</p></div>'
            '<p class="it-answer"><strong>Kurz gesagt:</strong> Intelligenz Tools beantwortet die Auswahlfrage: '
            'welches KI-Tool für welche Aufgabe, was kostet es, welche kostenlose Alternative gibt es. '
            'Bei KI-Nachrichten geht es zurück auf <a href="/">Intelligenz Welt</a>.</p>'
            + rubric_cards()
            + ('<h2>Ratgeber</h2>' + pillar_cards(pillars) if pillars else '')
            + '<h2>Neueste Artikel</h2>' + article_list(arts)
            + '<p><a href="/tools/verzeichnis/">Tool-Verzeichnis mit allen Porträts</a> · '
              '<a href="/tools/feed.xml">RSS-Feed von Intelligenz Tools</a> · '
              '<a href="/presse/intelligenz-tools/">Pressekit</a> · '
              '<a href="/redaktion/">Redaktionelle Grundsätze</a></p></main>')


def rubric_body(section, slug, label, desc, topics, arts, pillars):
    faq = [
        ('Was finde ich in der Rubrik %s?' % label, desc),
        ('Sind die Preise aktuell?', 'Jeder Vergleich nennt seinen Preisstand und die Quelle. Maßgeblich ist immer die offizielle Seite des Anbieters, weil sich Tarife schnell ändern.'),
        ('Gibt es Affiliate-Links?', 'Nein. Die Vergleiche sind redaktionell, ohne bezahlte Platzierung. Sollte sich das ändern, wird es gekennzeichnet.'),
    ]
    faq_html = ''.join('<h3>%s</h3><p>%s</p>' % (E(q), E(a)) for q, a in faq)
    others = ''.join('<li><a href="/tools/%s/">%s</a></li>' % (s, E(l)) for _sec, s, l, _d, _t in RUBRICS if s != slug)
    pcards = pillar_cards(pillars, slug)
    body = (CSS + '<main class="w"><nav aria-label="Brotkrumen"><a href="/tools/">Intelligenz Tools</a> / '
            + E(label) + '</nav>'
            + '<div class="hero"><h1>' + E(label) + '</h1><p>' + E(desc) + '</p></div>'
            + '<p class="it-answer"><strong>Kurz gesagt:</strong> ' + E(desc) + '</p>'
            + '<h2>Typische Fragen</h2><ul>' + ''.join('<li>%s</li>' % E(t) for t in topics) + '</ul>'
            + ('<h2>Ratgeber</h2>' + pcards if pcards else '')
            + '<h2>Artikel</h2>' + article_list(arts)
            + '<h2>Häufige Fragen</h2>' + faq_html
            + '<h2>Weitere Rubriken</h2><ul>' + others + '</ul>'
            + '<p><a href="/tools/' + slug + '/feed.xml">RSS-Feed dieser Rubrik</a> · '
              '<a href="/tools/">Alle Rubriken</a></p></main>')
    return body, faq


def pillar_body(x, pillars):
    toc = ''.join('<li><a href="#%s">%s</a></li>' % (E(s['id']), E(s['heading'])) for s in x['sections'])
    secs = ''
    for i, sec in enumerate(x['sections']):
        img = sec['image']
        loading = 'eager' if i == 0 else 'lazy'
        secs += ('<section id="%s"><h2>%s</h2>'
                 '<figure class="it-fig"><img src="/assets/editorial/tools-pillars/%s" srcset="/assets/editorial/tools-pillars/%s 800w, /assets/editorial/tools-pillars/%s 1600w" '
                 'sizes="(max-width:800px) 100vw, 900px" width="1600" height="900" alt="%s" loading="%s" decoding="async">'
                 '<figcaption>%s · Intelligenz Tools (KI-generiert)</figcaption></figure>%s</section>'
                 % (E(sec['id']), E(sec['heading']), E(img['file']), E(img['file'].replace('.jpg', '-800.jpg')),
                    E(img['file']), E(img['alt']), loading, E(img['caption']), render_blocks(sec['blocks'])))
    faq_html = ''.join('<h3>%s</h3><p>%s</p>' % (E(q['question']), E(q['answer'])) for q in x['faq'])
    others = [o for o in pillars if o['slug'] != x['slug']]
    sources = ''.join('<li><a href="%s" rel="noopener">%s</a> (abgerufen %s)</li>'
                      % (E(s['url']), E(s['title']), E(s.get('accessed', ''))) for s in x['sources'])
    return (CSS + '<main class="w"><nav aria-label="Brotkrumen"><a href="/tools/">Intelligenz Tools</a> / '
            '<a href="/tools/%s/">%s</a> / Ratgeber</nav>' % (E(x['rubric_slug']), E(RUBRIC_LABEL.get(x['section'], 'Ratgeber')))
            + '<div class="hero"><h1>%s</h1><p>%s</p></div>'
            '<p class="it-answer"><strong>Kurz gesagt:</strong> %s</p>'
            '<div class="it-take"><strong>Das Wichtigste</strong><ul>%s</ul></div>'
            '<nav class="it-toc" aria-label="Inhaltsverzeichnis"><strong>Inhalt</strong><ol>%s</ol></nav>'
            '%s'
            '<h2>Häufige Fragen</h2>%s'
            % (E(x['title']), E(x['dek']), E(x['short_answer']),
               ''.join('<li>%s</li>' % E(t) for t in x['key_takeaways']), toc, secs, faq_html)
            + '<h2>Weitere Ratgeber</h2>' + pillar_cards(others)
            + '<h2>Quellen</h2><ul>%s</ul>' % sources
            + '<p class="it-meta">Redaktion Intelligenz Tools, ein Teil von <a href="/">Intelligenz Welt</a> · '
              '<a href="/tools/feed.xml">RSS-Feed</a> · <a href="/redaktion/">Redaktionelle Grundsätze</a></p></main>')


CHROME_CSS = """<style>
.ito-head{background:rgba(255,255,255,.96);border-bottom:1px solid rgba(15,35,55,.08);position:sticky;top:0;z-index:20;backdrop-filter:blur(8px)}
.ito-head .top{display:flex;align-items:center;gap:16px;padding:14px 0 0}
.ito-brand{display:flex;align-items:center;gap:14px;text-decoration:none;color:#0f2337}
.ito-brand img{width:58px;height:58px}
.ito-word{font-size:31px;font-weight:850;letter-spacing:-.03em;line-height:1}
.ito-word b{color:#3888d8}
.ito-from{font-size:13px;color:#5b7186;margin-top:3px}
.ito-head .sp{flex:1}
.ito-search{display:flex;align-items:center;gap:8px;border:1px solid rgba(15,35,55,.1);border-radius:999px;padding:8px 8px 8px 16px}
.ito-search input{border:0;outline:0;font:inherit;font-size:14px;min-width:210px;background:none;color:#0f2337}
.ito-search button{border:0;background:#093a6a;color:#fff;border-radius:999px;padding:7px 14px;font:inherit;font-size:14px;font-weight:650;cursor:pointer}
.ito-iwlink{font-size:14px;font-weight:700;color:#093a6a;text-decoration:none;white-space:nowrap}
.ito-mainnav{display:flex;gap:4px;margin-top:12px;flex-wrap:wrap}
.ito-mainnav a{padding:9px 14px;font-size:15px;font-weight:600;color:#0f2337;text-decoration:none;border-radius:10px 10px 0 0}
.ito-mainnav a.on{background:#093a6a;color:#fff}
.ito-mainnav a:hover{background:#eef6fd}.ito-mainnav a.on:hover{background:#093a6a}
.ito-foot{background:#0f2337;color:#b9cbdd;margin-top:80px;padding:44px 0 28px;font-size:14px}
.ito-foot a{color:#cbd5e1;text-decoration:none}.ito-foot a:hover{color:#fff}
.ito-foot .cols{display:grid;grid-template-columns:1.6fr 1fr 1fr 1fr;gap:40px}
.ito-foot .brand{display:flex;align-items:center;gap:14px}
.ito-foot .brand img{width:52px;height:52px}
.ito-foot .word{font-size:26px;font-weight:850;letter-spacing:-.03em;color:#fff;line-height:1}
.ito-foot .word b{color:#3888d8}
.ito-foot .from{font-size:13px;color:#8fb6d9;margin-top:3px}
.ito-foot h4{color:#fff;margin:4px 0 12px;font-size:15px}
.ito-foot .cols a{display:block;margin:7px 0}
.ito-foot .base{border-top:1px solid rgba(255,255,255,.09);margin-top:30px;padding-top:16px;font-size:13px;display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}
.ito-foot .iw-consent-open{background:none;border:0;padding:0;margin:7px 0;font:inherit;color:#cbd5e1;cursor:pointer;text-align:left;display:block}
@media(max-width:900px){.ito-foot .cols{grid-template-columns:1fr 1fr}.ito-search{display:none}.ito-word{font-size:24px}.ito-brand img{width:46px;height:46px}}
@media(max-width:560px){.ito-foot .cols{grid-template-columns:1fr}.ito-iwlink{display:none}}
</style>"""


def tools_header(current='/tools/'):
    items = [('/tools/', 'Übersicht')] + [('/tools/%s/' % slug, label) for _s, slug, label, _d, _t in RUBRICS]
    nav = ''.join('<a href="%s"%s>%s</a>' % (h, ' class="on" aria-current="page"' if current == h else '', E(t))
                  for h, t in items)
    return (CHROME_CSS + '<header class="ito-head"><div class="w"><div class="top">'
            '<a class="ito-brand" href="/tools/" aria-label="Intelligenz Tools, von Intelligenz Welt">'
            '<img src="/assets/branding/logo.svg" alt="" width="58" height="58">'
            '<span><span class="ito-word">Intelligenz <b>Tools</b></span>'
            '<span class="ito-from" style="display:block">von Intelligenz Welt</span></span></a>'
            '<span class="sp"></span>'
            '<form class="ito-search" action="/suche/" method="get" role="search">'
            '<label class="sr" for="ito-q">Intelligenz Tools durchsuchen</label>'
            '<input id="ito-q" name="q" type="search" placeholder="Suche: ChatGPT Alternative, Bild-KI, kostenlos …">'
            '<button type="submit">Suchen</button></form>'
            '<a class="ito-iwlink" href="/">Zu Intelligenz Welt →</a></div>'
            '<nav class="ito-mainnav" aria-label="Rubriken von Intelligenz Tools">' + nav + '</nav>'
            '</div></header>')


def tools_footer(pillars=()):
    year = datetime.datetime.now().year
    rubrics = ''.join('<a href="/tools/%s/">%s</a>' % (slug, E(label)) for _s, slug, label, _d, _t in RUBRICS)
    guides = ''.join('<a href="/tools/%s/">%s</a>' % (x['slug'], E(x['title'].split(':')[0])) for x in pillars[:6])
    return ('<footer class="ito-foot"><div class="w"><div class="cols"><div>'
            '<a class="brand" href="/tools/" aria-label="Intelligenz Tools, von Intelligenz Welt">'
            '<img src="/assets/branding/logo.svg" alt="" width="52" height="52">'
            '<span><span class="word">Intelligenz <b>Tools</b></span>'
            '<span class="from" style="display:block">von Intelligenz Welt</span></span></a>'
            '<p style="line-height:1.6;max-width:340px">KI-Tool-Sparte von Intelligenz Welt. '
            'Vergleiche, Alternativen und Anleitungen mit Preisstand und Quellen.</p></div>'
            '<div><h4>Rubriken</h4>' + rubrics + '</div>'
            '<div><h4>Ratgeber</h4>' + guides + '</div>'
            '<div><h4>Mehr</h4><a href="/">Intelligenz Welt</a><a href="/technik/">Intelligenz Technik</a>'
            '<a href="/tools/feed.xml">RSS-Feed</a><a href="/tools/verzeichnis/">Tool-Verzeichnis</a>'
            '<a href="/presse/intelligenz-tools/">Pressekit</a><a href="/redaktion/">Redaktion</a>'
            '<a href="/kontakt/">Kontakt</a><a href="/impressum/">Impressum</a><a href="/datenschutz/">Datenschutz</a>'
            '<button type="button" class="iw-consent-open" data-iw-consent-open>Datenschutzeinstellungen</button>'
            '<span id="iw-consent-status" class="sr" role="status"></span></div>'
            '</div><div class="base"><span>© %d Intelligenz Tools · von Intelligenz Welt</span>'
            '<span>Herausgeber: <a href="/redakteur/philipp-paulik/" rel="author">Philipp Paulik</a></span></div>'
            '</div></footer>' % year)


def apply_chrome(out, pillars):
    """Eigener Header/Footer nur auf /tools/-Seiten."""
    base_dir = Path(out) / 'tools'
    if not base_dir.is_dir():
        return 0
    n = 0
    for f in base_dir.rglob('*.html'):
        rel = '/' + f.relative_to(out).as_posix().replace('index.html', '')
        t = f.read_text(encoding='utf-8')
        i = t.find('<header')
        j = t.find('</header>', i)
        if i < 0 or j < 0:
            continue
        current = '/tools/'
        for _s, slug, _l, _d, _t in RUBRICS:
            if rel.startswith('/tools/%s/' % slug):
                current = '/tools/%s/' % slug
        t = t[:i] + tools_header(current) + t[j + len('</header>'):]
        k = t.rfind('<footer')
        m = t.find('</footer>', k)
        if k >= 0 and m >= 0:
            t = t[:k] + tools_footer(pillars) + t[m + len('</footer>'):]
        t = t.replace('<meta property="og:site_name" content="Intelligenz Welt">',
                      '<meta property="og:site_name" content="Intelligenz Tools">', 1)
        t = t.replace('<link rel="alternate" type="application/rss+xml" title="Intelligenz Welt" href="/feed.xml">',
                      '<link rel="alternate" type="application/rss+xml" title="Intelligenz Tools" href="/tools/feed.xml">', 1)
        f.write_text(t, encoding='utf-8')
        n += 1
    return n


def feed_xml(base, title, path, arts):
    items = ''
    for a in arts[:30]:
        pub = a.get('published', '')
        try:
            dt = datetime.datetime.fromisoformat(pub.replace('Z', '+00:00'))
            pub = email.utils.format_datetime(dt)
        except Exception:
            pass
        items += ('<item><title>%s</title><link>%s%s</link><guid>%s%s</guid><description>%s</description><pubDate>%s</pubDate></item>'
                  % (E(a['title']), base, article_path(a), base, article_path(a), E(a.get('dek', '')), E(pub)))
    return ('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>%s</title>'
            '<link>%s%s</link><description>KI-Tool-Vergleiche, Alternativen und Anleitungen von Intelligenz Tools.</description>'
            '<language>de</language>%s</channel></rss>' % (E(title), base, path, items))


def copy_pillar_images(out, root):
    src = Path(root) / 'content' / 'images' / 'tools-pillars'
    if src.is_dir():
        dst = Path(out) / 'assets' / 'editorial' / 'tools-pillars'
        dst.mkdir(parents=True, exist_ok=True)
        for f in src.iterdir():
            if f.is_file():
                shutil.copy(f, dst / f.name)


def patch_sitemap(out, base, paths, pillars):
    sm = Path(out) / 'sitemap.xml'
    if not sm.exists():
        return
    x = sm.read_text(encoding='utf-8')
    if 'xmlns:image' not in x:
        x = x.replace('<urlset ', '<urlset xmlns:image="http://www.google.com/schemas/sitemap-image/1.1" ', 1)
    add = ''
    for p in paths:
        url = base + p
        if '<loc>%s</loc>' % url not in x:
            add += '<url><loc>%s</loc></url>' % url
    for pil in pillars:
        url = '%s/tools/%s/' % (base, pil['slug'])
        if '<loc>%s</loc>' % url in x:
            continue
        imgs = ''.join('<image:image><image:loc>%s/assets/editorial/tools-pillars/%s</image:loc>'
                       '<image:title>%s</image:title><image:caption>%s</image:caption></image:image>'
                       % (base, E(sec['image']['file']), E(sec['image']['alt']), E(sec['image']['caption']))
                       for sec in pil['sections'])
        add += '<url><loc>%s</loc>%s</url>' % (url, imgs)
    if add:
        x = x.replace('</urlset>', add + '</urlset>', 1)
        sm.write_text(x, encoding='utf-8')


def emit(page, out, base, root=None):
    root = Path(root) if root else ROOT
    out = Path(out)
    arts = load_tools_articles(root)
    pillars = load_pillars(root)
    paths = []

    ld = {'@context': 'https://schema.org', '@graph': [
        tools_org(base),
        {'@type': 'CollectionPage', 'name': 'Intelligenz Tools', 'url': base + '/tools/',
         'description': 'KI-Tool-Vergleiche, Alternativen und Anleitungen mit Preisstand und Quellen.',
         'inLanguage': 'de', 'isPartOf': {'@type': 'WebSite', 'name': 'Intelligenz Welt', 'url': base + '/'}}]}
    paths.append(page('/tools/', 'KI-Tools vergleichen: Alternativen, Preise, Anleitungen | Intelligenz Tools',
                      'KI-Tools im Vergleich: ChatGPT-Alternativen, Bild- und Video-KIs, kostenlose Tools und Anleitungen mit Preisstand und Quellen.',
                      hub_body(arts, pillars), ld))
    for section, slug, label, desc, topics in RUBRICS:
        sub = [a for a in arts if a['section'] == section]
        body, faq = rubric_body(section, slug, label, desc, topics, sub, pillars)
        ld = {'@context': 'https://schema.org', '@graph': [
            tools_org(base),
            {'@type': 'CollectionPage', 'name': label + ' | Intelligenz Tools', 'url': '%s/tools/%s/' % (base, slug),
             'description': desc, 'inLanguage': 'de'},
            {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q,
             'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]},
            {'@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'Intelligenz Tools', 'item': base + '/tools/'},
                {'@type': 'ListItem', 'position': 2, 'name': label, 'item': '%s/tools/%s/' % (base, slug)}]}]}
        paths.append(page('/tools/%s/' % slug, '%s: KI-Tools im Vergleich | Intelligenz Tools' % label,
                          desc[:160], body, ld))
        d = out / 'tools' / slug
        d.mkdir(parents=True, exist_ok=True)
        (d / 'feed.xml').write_text(feed_xml(base, 'Intelligenz Tools: ' + label, '/tools/%s/' % slug, sub), encoding='utf-8')
    for pil in pillars:
        ld = {'@context': 'https://schema.org', '@graph': [
            {'@type': 'Article', 'headline': pil['title'], 'description': pil['dek'],
             'url': '%s/tools/%s/' % (base, pil['slug']), 'inLanguage': 'de',
             'publisher': tools_org(base),
             'author': {'@type': 'Person', '@id': 'https://philipp-paulik.de/#person', 'name': 'Philipp Paulik'},
             'image': [{'@type': 'ImageObject', 'url': '%s/assets/editorial/tools-pillars/%s' % (base, s['image']['file']),
                        'width': 1600, 'height': 900, 'caption': s['image']['caption']} for s in pil['sections']],
             'citation': [s['url'] for s in pil['sources']]},
            {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q['question'],
             'acceptedAnswer': {'@type': 'Answer', 'text': q['answer']}} for q in pil['faq']]},
            {'@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'Intelligenz Tools', 'item': base + '/tools/'},
                {'@type': 'ListItem', 'position': 2, 'name': RUBRIC_LABEL.get(pil['section'], 'Ratgeber'),
                 'item': '%s/tools/%s/' % (base, pil['rubric_slug'])},
                {'@type': 'ListItem', 'position': 3, 'name': pil['title'], 'item': '%s/tools/%s/' % (base, pil['slug'])}]}]}
        paths.append(page('/tools/%s/' % pil['slug'], pil['title'] + ' | Intelligenz Tools',
                          pil['dek'], pillar_body(pil, pillars), ld, typ='article'))
    press = (CSS + '<main class="w"><nav aria-label="Brotkrumen"><a href="/presse/">Presse</a> / Intelligenz Tools</nav>'
             '<div class="hero"><h1>Pressekit Intelligenz Tools</h1>'
             '<p>KI-Tool-Sparte von Intelligenz Welt: Vergleiche, Alternativen und Anleitungen mit Preisstand und Quellen.</p></div>'
             '<p class="it-answer"><strong>Kurz gesagt:</strong> Intelligenz Tools beantwortet die Auswahlfrage, '
             'welches KI-Tool für welche Aufgabe taugt, was es kostet und welche kostenlose Alternative es gibt.</p>'
             '<h2>Boilerplate</h2><p>Intelligenz Tools ist die KI-Tool-Sparte von Intelligenz Welt. '
             'Die Redaktion vergleicht Chatbots, Bild-, Video- und Audio-KIs, Produktivitäts- und Coding-Tools '
             'mit Preisstand, Quellen und klaren Grenzen, ohne bezahlte Platzierung.</p>'
             '<h2>Logo und Farben</h2><p>Wortmarke: Intelligenz <strong>Tools</strong>, darunter „von Intelligenz Welt“. '
             'Farben: Tiefblau #093A6A, IW-Blau #3888D8, Hellblau #BFE3F5, Tintenblau #0F2337. '
             'Logo nicht verzerren oder umfärben, Schutzzone einhalten.</p>'
             '<h2>Kontakt</h2><p>Herausgeber: <a href="/redakteur/philipp-paulik/" rel="author">Philipp Paulik</a>, '
             'Media- und Webdesigner, KI-Experte und Stratege, Buchautor. Kontakt über die '
             '<a href="/kontakt/">Kontaktseite</a>.</p></main>')
    ld = {'@context': 'https://schema.org', '@graph': [tools_org(base),
          {'@type': 'AboutPage', 'name': 'Pressekit Intelligenz Tools', 'url': base + '/presse/intelligenz-tools/', 'inLanguage': 'de'}]}
    paths.append(page('/presse/intelligenz-tools/', 'Pressekit Intelligenz Tools | Intelligenz Welt',
                      'Pressekit von Intelligenz Tools: Boilerplate, Logo, Farben und Kontakt der KI-Tool-Sparte von Intelligenz Welt.',
                      press, ld))
    (out / 'tools').mkdir(parents=True, exist_ok=True)
    (out / 'tools' / 'feed.xml').write_text(feed_xml(base, 'Intelligenz Tools', '/tools/', arts), encoding='utf-8')
    copy_pillar_images(out, root)
    patch_sitemap(out, base, ['/tools/'] + ['/tools/%s/' % slug for _s, slug, *_ in RUBRICS], pillars)
    chrome_pages = apply_chrome(out, pillars)
    print('iw_tools: chrome on %d tools pages' % chrome_pages)
    print('iw_tools: %d pages, %d tools articles, %d pillars' % (len(paths), len(arts), len(pillars)))
    return paths
