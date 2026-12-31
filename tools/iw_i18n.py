#!/usr/bin/env python3
"""Intelligenz Welt: weitere Sprachausgaben (/es/, /nl/) plus saubere hreflang-Gruppen.

Laeuft als Post-Build-Schritt nach tools/en_pilot.py und tools/articles.py, weil die
Seitenhuelle (Kopf, Navigation, Footer) aus der fertigen deutschen Ausgabe uebernommen
wird und die deutschen Artikel fuer die hreflang-Gruppen schon existieren muessen.

Eingabe : content/<lang>/articles/<slug>.json            (Format: docs/I18N.md)
          content/<lang>/pages/<slug>.json               (uebersetzte Einzelseiten, optional)
Ausgabe : <out>/<lang>/...            Hub, Artikelliste, Artikel
          <out>/<lang>/sitemap.xml, feed.xml, news-sitemap.xml
          hreflang-Gruppen in deutschen, englischen und uebersetzten Seiten (idempotent)
          robots.txt + llms.txt ergaenzt

Aufruf  : python3 tools/iw_i18n.py <out-dir>            (nur Standardbibliothek)
"""
import datetime
import email.utils
import glob
import html
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit
from xml.sax.saxutils import escape

BASE = 'https://intelligenz-welt.de'
ROOT = Path(__file__).resolve().parents[1]
SCHEMA = 'https://schema.org'
IMAGE_NS = 'http://www.google.com/schemas/sitemap-image/1.1'
NEWS_NS = 'http://www.google.com/schemas/sitemap-news/0.9'
SLUG = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*\Z')
CITE = re.compile(r'\[\^?(\d+)(?:\s*(?:,|\u2013|-)\s*\d+)*\]')
TYPES = {'news': 'NewsArticle', 'analysis': 'NewsArticle', 'explainer': 'Article'}
DE_ARTICLE = '/artikel/%s/'
EN_ARTICLE = '/en/articles/%s/'

E = lambda s: html.escape(s or '', quote=True)

LANGS = {
    'es': {
        'name': 'Español',
        'html_lang': 'es',
        'home': '/es/',
        'list': '/es/articulos/',
        'home_title': 'Noticias de IA, modelos y agentes: Intelligenz Welt en español',
        'home_desc': ('Intelligenz Welt en español: noticias de inteligencia artificial, '
                      'análisis de modelos, agentes y herramientas, con fuentes primarias y límites claros.'),
        'h1': 'Noticias de IA en español',
        'list_h1': 'Artículos de IA en español',
        'list_title': 'Artículos sobre inteligencia artificial en español',
        'list_desc': ('Análisis y noticias de IA en español: modelos, agentes, investigación y herramientas, '
                      'cada pieza con sus fuentes enlazadas.'),
        'labels': {
            'key': 'Puntos clave', 'faq': 'Preguntas frecuentes', 'sources': 'Fuentes',
            'by': 'Por', 'edition': 'Edición en español', 'articles': 'Artículos', 'home': 'Inicio',
            'published': 'Publicado', 'updated': 'Actualizado', 'readmore': 'Más artículos',
            'back': 'Volver a la edición en español', 'note': ('Trabajo editorial con apoyo de IA, traducido del original alemán '
                                                               'y editado bajo la responsabilidad de Philipp Paulik. Las cifras provienen '
                                                               'de las fuentes enlazadas.'),
            'other': 'Esta página también está disponible en', 'lead': 'Últimas piezas',
            'noscript': 'Todavía no hay artículos en español.',
            'langlink': 'Deutsch', 'german': 'Versión original en alemán',
        },
        'date': lambda d: '%d de %s de %d' % (d.day, ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio',
                                                      'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'][d.month - 1], d.year),
        'og_locale': 'es_ES',
    },
    'nl': {
        'name': 'Nederlands',
        'html_lang': 'nl',
        'home': '/nl/',
        'list': '/nl/artikelen/',
        'home_title': 'AI-nieuws, modellen en agenten: Intelligenz Welt in het Nederlands',
        'home_desc': ('Intelligenz Welt in het Nederlands: nieuws over kunstmatige intelligentie, analyses van modellen, '
                      'agenten en tools, met primaire bronnen en duidelijke grenzen.'),
        'h1': 'AI-nieuws in het Nederlands',
        'list_h1': 'AI-artikelen in het Nederlands',
        'list_title': 'Artikelen over kunstmatige intelligentie in het Nederlands',
        'list_desc': ('AI-analyses en nieuws in het Nederlands: modellen, agenten, onderzoek en tools, '
                      'elk stuk met de gebruikte bronnen erbij.'),
        'labels': {
            'key': 'Kernpunten', 'faq': 'Veelgestelde vragen', 'sources': 'Bronnen',
            'by': 'Door', 'edition': 'Nederlandse editie', 'articles': 'Artikelen', 'home': 'Start',
            'published': 'Gepubliceerd', 'updated': 'Bijgewerkt', 'readmore': 'Meer artikelen',
            'back': 'Terug naar de Nederlandse editie', 'note': ('Redactioneel werk met AI-ondersteuning, vertaald uit het Duits '
                                                                 'en bewerkt onder verantwoordelijkheid van Philipp Paulik. Cijfers komen '
                                                                 'uit de gelinkte bronnen.'),
            'other': 'Deze pagina is ook beschikbaar in', 'lead': 'Nieuwste stukken',
            'noscript': 'Er zijn nog geen Nederlandse artikelen.',
            'langlink': 'Deutsch', 'german': 'Duitse originele versie',
        },
        'date': lambda d: '%d %s %d' % (d.day, ['januari', 'februari', 'maart', 'april', 'mei', 'juni', 'juli',
                                                'augustus', 'september', 'oktober', 'november', 'december'][d.month - 1], d.year),
        'og_locale': 'nl_NL',
    },
}

LANGS['en'] = {
    'name': 'English',
    'html_lang': 'en',
    'home': '/en/',
    'list': '/en/articles/',
    'home_title': 'AI news, companies and models in English',
    'home_desc': 'English edition of Intelligenz Welt: AI news, company and model portraits with primary sources.',
    'h1': 'AI news in English',
    'list_h1': 'AI articles in English',
    'list_title': 'AI articles in English',
    'list_desc': 'English articles from Intelligenz Welt with linked sources.',
    'labels': {
        'key': 'Key points', 'faq': 'Frequently asked questions', 'sources': 'Sources',
        'by': 'By', 'edition': 'English edition', 'articles': 'Articles', 'home': 'Home',
        'published': 'Published', 'updated': 'Updated', 'readmore': 'More articles',
        'back': 'Back to the English edition', 'note': ('Editorial summary with AI assistance, translated from the German original '
                                                       'and edited under the responsibility of Philipp Paulik. Figures come from the '
                                                       'linked sources.'),
        'other': 'This page is also available in', 'lead': 'Latest', 'noscript': 'No English articles yet.',
        'langlink': 'Deutsch', 'german': 'German original',
    },
    'date': lambda d: '%s %d, %d' % (['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August',
                                      'September', 'October', 'November', 'December'][d.month - 1], d.day, d.year),
    'og_locale': 'en_US',
}

EDITIONS = ('es', 'nl')
PAGE_LANGS = ('en', 'es', 'nl')

CSS = '''<style>
.iw-i18n .p-lead{font-size:1.12rem;color:var(--mut)}
.iw-i18n-article{max-width:780px;margin:0 auto;padding:0 0 32px;overflow-wrap:anywhere}
.iw-i18n-article h1{font-size:34px;line-height:1.18;letter-spacing:-.02em;margin:10px 0 12px}
.iw-i18n-article .iw-dek{font-size:1.16rem;color:var(--mut);margin:0 0 14px}
.iw-i18n-article .iw-by{color:var(--mut);font-size:.9rem;margin:0 0 20px}
.iw-i18n-article figure{margin:24px 0}.iw-i18n-article figure img{display:block;width:100%;height:auto;border-radius:12px}
.iw-i18n-article figcaption{color:var(--mut);font-size:.85rem;margin-top:8px}
.iw-i18n-article h2{margin:30px 0 10px}.iw-i18n-article p{font-size:17px;line-height:1.7}
.iw-i18n-article a{text-decoration:underline;text-underline-offset:3px}
.iw-i18n-article .iw-key{border:1px solid var(--line);border-radius:12px;padding:14px 18px;margin:22px 0;background:var(--soft)}
.iw-i18n-article .iw-key h2{font-size:16px;margin:0 0 8px;text-transform:uppercase;letter-spacing:.05em;color:var(--mut)}
.iw-i18n-article details{border:1px solid var(--line);border-radius:10px;padding:10px 14px;margin:8px 0}
.iw-i18n-article summary{cursor:pointer;font-weight:600}
.iw-i18n-article .iw-src li{margin:6px 0}
.iw-i18n-article .iw-note{font-size:13px;color:var(--mut);border-top:1px solid var(--line);margin-top:28px;padding-top:14px}
.iw-i18n-article .iw-callout{border:1px solid var(--line);background:var(--soft);border-radius:10px;padding:14px 18px;margin:20px 0}
.iw-switch{font-size:13px;color:var(--mut);margin:0 0 18px}
.iw-switch a{text-decoration:underline;text-underline-offset:2px}
.iw-cards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px;margin:26px 0}
.iw-cards article{border:1px solid var(--line);border-radius:14px;padding:16px}
.iw-cards img{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;border-radius:10px}
.iw-cards h2{font-size:19px;line-height:1.3;margin:12px 0 6px}
.iw-cards p{color:var(--mut);font-size:15px;margin:0 0 8px}
.iw-cards time{font-size:13px;color:var(--mut)}
@media(max-width:760px){.iw-cards{grid-template-columns:minmax(0,1fr)}.iw-i18n-article h1{font-size:27px}}
</style>'''


def err(msg):
    raise ValueError(msg)


def text(v):
    return isinstance(v, str) and bool(v.strip())


def web_url(v):
    if not text(v) or any(c.isspace() for c in v):
        return False
    u = urlsplit(v)
    return u.scheme == 'https' and bool(u.hostname) and not (u.username or u.password)


# ---------------------------------------------------------------- input

def load(lang, now=None):
    now = now or datetime.datetime.now(datetime.timezone.utc)
    cfg = LANGS[lang]
    out, errors = [], []
    for f in sorted((ROOT / 'content' / lang / 'articles').glob('*.json')):
        try:
            a = json.loads(f.read_text(encoding='utf-8'))
            s = f.stem
            if a.get('slug') != s or not SLUG.fullmatch(s):
                err('slug must match the lowercase kebab-case filename')
            if a.get('lang') != lang:
                err('lang must be ' + lang)
            if a.get('type') not in TYPES:
                err('type must be news, analysis or explainer')
            if not text(a.get('source_slug')) or not SLUG.fullmatch(a['source_slug']):
                err('source_slug must be the German article slug')
            if not (ROOT / 'content' / 'articles' / (a['source_slug'] + '.json')).is_file():
                err('source_slug %r has no German article' % a['source_slug'])
            if not text(a.get('title')) or len(a['title']) > 110:
                err('title must have 1-110 characters')
            if not text(a.get('dek')) or not 60 <= len(a['dek']) <= 300:
                err('dek must have 60-300 characters')
            for k in ('published', 'modified'):
                a['_' + k] = datetime.datetime.fromisoformat(a[k])
                if 'T' not in a[k] or a['_' + k].utcoffset() is None:
                    err(k + ' must be ISO 8601 with a time and timezone')
            if a['_modified'] < a['_published']:
                err('modified cannot precede published')
            for k, minimum in (('tags', 1), ('key_takeaways', 3)):
                if not (isinstance(a.get(k), list) and len(a[k]) >= minimum and all(text(x) for x in a[k])):
                    err('%s needs at least %d nonempty strings' % (k, minimum))
            if not (isinstance(a.get('sources'), list) and len(a['sources']) >= 2):
                err('at least two sources required')
            if not all(text(x.get('title')) and text(x.get('publisher')) and web_url(x.get('url')) for x in a['sources']):
                err('sources need title, publisher and valid HTTPS URLs')
            if len({x['url'] for x in a['sources']}) != len(a['sources']):
                err('duplicate source URL')
            h = a.get('hero') or {}
            if not (text(h.get('alt')) and text(h.get('caption'))):
                err('hero needs alt and caption')
            if not isinstance(h.get('ai_generated'), bool):
                err('hero needs a boolean ai_generated')
            if not (isinstance(a.get('body'), list) and any(b.get('t') == 'p' for b in a['body'])):
                err('body must contain a paragraph')
            copy = list(a['key_takeaways'])
            for b in a['body']:
                t = b.get('t')
                if t in ('p', 'h2', 'h3', 'blockquote'):
                    if not text(b.get('x')):
                        err(t + ' needs text')
                    copy.append(b['x'])
                elif t in ('ul', 'ol'):
                    if not (isinstance(b.get('items'), list) and b['items'] and all(text(x) for x in b['items'])):
                        err(t + ' needs nonempty items')
                    copy.extend(b['items'])
                elif t == 'callout':
                    if not text(b.get('x')):
                        err('callout needs text')
                    copy.append(b['x'])
                else:
                    err('unsupported body block: %r' % t)
            faq = a.get('faq') or []
            if not (isinstance(faq, list) and all(text(q.get('q')) and text(q.get('a')) for q in faq)):
                err('faq requires a list of q/a pairs')
            copy.extend(q['a'] for q in faq)
            refs = [int(n) for x in copy for c in CITE.finditer(x) for n in re.findall(r'\d+', c[0])]
            if refs and not all(1 <= n <= len(a['sources']) for n in refs):
                err('numbered citations must stay within the source list')
            img = a.get('image') or (a['source_slug'] + '.jpg')
            if not (ROOT / 'content' / 'images' / img).is_file():
                err('no hero image content/images/%s (set "image" to override)' % img)
            a['image'] = img
            if a['_published'] <= now:
                out.append(a)
        except (ValueError, KeyError, TypeError, OSError) as e:
            errors.append('%s/%s: %s' % (lang, f.name, e))
    if errors:
        raise ValueError('i18n editorial input:\n' + '\n'.join(errors))
    return sorted(out, key=lambda a: (a['_published'], a['slug']), reverse=True)


def load_pages(lang):
    """Uebersetzte Einzelseiten: content/<lang>/pages/<slug>.json mit 'path' (z. B. /es/anthropic/)."""
    out = []
    for f in sorted((ROOT / 'content' / lang / 'pages').glob('*.json')):
        a = json.loads(f.read_text(encoding='utf-8'))
        if a.get('lang') != lang:
            err('%s: lang must be %s' % (f.name, lang))
        if not text(a.get('path')) or not a['path'].startswith('/' + lang + '/'):
            err('%s: path must start with /%s/' % (f.name, lang))
        for k in ('title', 'dek'):
            if not text(a.get(k)):
                err('%s: %s missing' % (f.name, k))
        if not isinstance(a.get('body'), list) or not a['body']:
            err('%s: body missing' % f.name)
        out.append(a)
    return out


# ---------------------------------------------------------------- html

def inline(t):
    t = E(t)
    t = re.sub(r'\[\^(\d+)\]', _cite, t)
    t = re.sub(r'\[(\d+)(?:\s*(?:,|\u2013|-)\s*\d+)*\]', _cite, t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'(?<!\*)\*([^*]+?)\*(?!\*)', r'<em>\1</em>', t)
    return re.sub(r'\[([^\]]+)\]\((https?://[^)\s]+|/[^)\s]*)\)',
                  lambda m: '<a href="%s"%s>%s</a>' % (m.group(2), '' if m.group(2).startswith('/') else ' rel="noopener"', m.group(1)), t)


def _cite(m):
    nums = [int(x) for x in re.findall(r'\d+', m.group(0))]
    if NSRC[0] and any(n < 1 or n > NSRC[0] for n in nums):
        return m.group(0)
    sep = '\u2013' if (len(nums) == 2 and re.search(r'[\u2013-]', m.group(0))) else ', '
    return '<sup class="cr">[' + sep.join('<a id="@@c%d@@" href="#q%d">%d</a>' % (n, n, n) for n in nums) + ']</sup>'


NSRC = [0]


def finalize_cites(h):
    ids = {}

    def sub(m):
        n = int(m.group(1))
        k = len(ids.setdefault(n, [])) + 1
        cid = 'cr%d-%d' % (n, k)
        ids[n].append(cid)
        return cid

    h = re.sub(r'@@c(\d+)@@', sub, h)

    def bk(m):
        n = int(m.group(1))
        l = ids.get(n, [])
        return ''.join(' <a class="bk" href="#%s">\u21a9%s</a>' % (c, str(k + 1) if len(l) > 1 else '')
                       for k, c in enumerate(l[:6]))

    return re.sub(r'@@BK(\d+)@@', bk, h)


def shell(out):
    """Kopf, Kopfbereich und Fuss der fertigen deutschen Ausgabe uebernehmen."""
    t = (Path(out) / 'impressum' / 'index.html').read_text(encoding='utf-8')
    i = t.index('</header>') + len('</header>')
    f = t.index('<footer', i)
    # Inline-Skripte zwischen Header und Footer (Burger-Menue, Ticker) gehoeren zur Huelle.
    scripts = ''.join(re.findall(r'<script>.*?</script>', t[i:f], re.S))
    return t[:t.index('<body>')], t[t.index('<body>'):i] + scripts, t[f:]


def head(head0, lang, title, desc, url, og_type, image=None, alt='', published=None, modified=None, extra=''):
    cfg = LANGS[lang]
    h = head0.replace('<html lang="de"', '<html lang="%s"' % cfg['html_lang'], 1)
    h = re.sub(r'<title>.*?</title>', '', h, flags=re.S)
    for pat in (r'<meta name="description"[^>]*>', r'<link rel="canonical"[^>]*>',
                r'<meta property="og:[^"]*"[^>]*>', r'<meta name="twitter:[^"]*"[^>]*>',
                r'<link rel="alternate" type="application/rss\+xml"[^>]*>',
                r'<link rel="alternate" hreflang="[^"]*"[^>]*>'):
        h = re.sub(pat, '', h)
    new = ('<title>%s</title><meta name="description" content="%s"><link rel="canonical" href="%s">'
           '<meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s">'
           '<meta property="og:type" content="%s"><meta property="og:locale" content="%s">'
           '<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="%s">'
           '<meta name="twitter:description" content="%s">'
           '<link rel="alternate" type="application/rss+xml" title="Intelligenz Welt (%s)" href="%sfeed.xml">'
           % (E(title), E(desc), url, E(title), E(desc), url, og_type, cfg['og_locale'], E(title), E(desc), cfg['name'], cfg['home']))
    if image:
        new += ('<meta property="og:image" content="%s"><meta property="og:image:width" content="1600">'
                '<meta property="og:image:height" content="900"><meta property="og:image:alt" content="%s">'
                '<meta name="twitter:image" content="%s"><meta name="twitter:image:alt" content="%s">') % (image, E(alt), image, E(alt))
    if published:
        new += ('<meta property="article:published_time" content="%s"><meta property="article:modified_time" content="%s">'
                % (published, modified or published))
    return h.replace('</head>', new + extra + CSS + '</head>', 1)


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace('</', '<\\/') + '</script>'


def switch(lang, links):
    """Sprachumschalter: nur Sprachen, die es fuer diese Seite wirklich gibt."""
    parts = []
    for code, label, url in links:
        if not url:
            continue
        if code == lang:
            parts.append('<strong>%s</strong>' % E(label))
        else:
            parts.append('<a href="%s" hreflang="%s" lang="%s">%s</a>' % (url, code, code, E(label)))
    if not parts:
        return ''
    return '<p class="iw-switch">%s: %s</p>' % (E(LANGS[lang]['labels']['other']), ' · '.join(parts))


LANG_LABEL = {'de': 'Deutsch', 'en': 'English', 'es': 'Español', 'nl': 'Nederlands'}


def body_html(a):
    out = []
    for b in a['body']:
        t = b['t']
        if t in ('p', 'h2', 'h3', 'blockquote'):
            out.append('<%s>%s</%s>' % (t, inline(b['x']), t))
        elif t in ('ul', 'ol'):
            out.append('<%s>%s</%s>' % (t, ''.join('<li>%s</li>' % inline(x) for x in b['items']), t))
        elif t == 'callout':
            out.append('<aside class="iw-callout"><b>%s</b><p>%s</p></aside>' % (E(b.get('title') or 'Info'), inline(b['x'])))
        elif t == 'table':
            cap = '<caption>%s</caption>' % E(b['caption']) if b.get('caption') else ''
            head = ''.join('<th scope="col">%s</th>' % inline(c) for c in b.get('head', []))
            rows = ''.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % inline(c) for c in r) for r in b['rows'])
            out.append('<div class="tw"><table class="data">%s<thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'
                       % (cap, head, rows))
    return '\n'.join(out)


def article_inner(a, lang, fam):
    cfg = LANGS[lang]
    L = cfg['labels']
    NSRC[0] = len(a['sources'])
    h = a['hero']
    img = '/assets/editorial/' + a['image']
    cap = E(h['caption']) + (' · ' + E(h.get('credit')) if h.get('credit') else (' · IA' if lang == 'es' else ' · AI'))
    faq = ''
    if a.get('faq'):
        faq = ('<h2 id="faq">%s</h2>' % L['faq'] +
               ''.join('<details><summary>%s</summary><p>%s</p></details>' % (E(q['q']), inline(q['a'])) for q in a['faq']))
    src = ''.join('<li id="q%d"><a href="%s" rel="noopener" target="_blank">%s</a> (%s%s)@@BK%d@@</li>'
                  % (i + 1, E(x['url']), E(x['title']), E(x['publisher']),
                     (', ' + E(x['accessed'])) if x.get('accessed') else '', i + 1)
                  for i, x in enumerate(a['sources']))
    links = [(code, LANG_LABEL[code], fam.get(code)) for code in ('de', 'en', 'es', 'nl')]
    inner = ('<article class="iw-i18n-article">'
             '<nav class="p-breadcrumb"><a href="%s">%s</a> / <a href="%s">%s</a></nav>'
             '<h1>%s</h1><p class="iw-dek">%s</p>'
             '<p class="iw-by">%s <a href="/redakteur/philipp-paulik/" hreflang="de">Philipp Paulik</a> · '
             '<time datetime="%s">%s</time></p>%s'
             '<figure><img src="%s" alt="%s" width="1600" height="900" fetchpriority="high"><figcaption>%s</figcaption></figure>'
             '<section class="iw-key"><h2>%s</h2><ul>%s</ul></section>%s%s'
             '<h2 id="quellen">%s</h2><ol class="iw-src">%s</ol>'
             '<p class="iw-note">%s</p></article>'
             % (cfg['home'], L['edition'], cfg['list'], L['articles'],
                E(a['title']), E(a['dek']), L['by'], a['published'], cfg['date'](a['_published']),
                switch(lang, links), img, E(h['alt']), cap,
                L['key'], ''.join('<li>%s</li>' % inline(x) for x in a['key_takeaways']),
                body_html(a), faq, L['sources'], src, L['note']))
    NSRC[0] = 0
    return finalize_cites(inner)


def article_page(a, lang, fam, out, head0, top, foot):
    cfg = LANGS[lang]
    path = cfg['list'] + a['slug'] + '/'
    url = BASE + path
    img = BASE + '/assets/editorial/' + a['image']
    image_ld = {'@type': 'ImageObject', 'url': img, 'width': 1600, 'height': 900,
                'caption': a['hero']['caption'], 'description': a['hero']['alt'],
                'creditText': a['hero'].get('credit') or 'Intelligenz Welt',
                'creator': {'@type': 'Organization', 'name': 'Intelligenz Welt'}}
    if a['hero']['ai_generated']:
        image_ld['digitalSourceType'] = 'http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia'
    graph = [{'@type': TYPES[a['type']], 'inLanguage': cfg['html_lang'], 'headline': a['title'], 'description': a['dek'],
              'datePublished': a['published'], 'dateModified': a['modified'], 'image': [image_ld],
              'author': {'@type': 'Person', 'name': 'Philipp Paulik', 'url': BASE + '/redakteur/philipp-paulik/'},
              'publisher': {'@type': 'Organization', 'name': 'Intelligenz Welt', 'url': BASE + '/'},
              'mainEntityOfPage': url, 'keywords': a['tags'], 'isAccessibleForFree': True,
              'translationOfWork': {'@type': 'CreativeWork', 'url': BASE + DE_ARTICLE % a['source_slug']},
              'citation': [x['url'] for x in a['sources']]},
             {'@type': 'BreadcrumbList', 'itemListElement': [
                 {'@type': 'ListItem', 'position': 1, 'name': 'Intelligenz Welt', 'item': BASE + '/'},
                 {'@type': 'ListItem', 'position': 2, 'name': cfg['labels']['articles'], 'item': BASE + cfg['list']},
                 {'@type': 'ListItem', 'position': 3, 'name': a['title'], 'item': url}]}]
    if a.get('faq'):
        graph.append({'@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q['q'], 'acceptedAnswer': {'@type': 'Answer', 'text': q['a']}} for q in a['faq']]})
    title = a.get('seo_title') or (a['title'] + ' | Intelligenz Welt')
    desc = a.get('seo_desc') or a['dek']
    h = head(head0, lang, title, desc, url, 'article', img, a['hero']['alt'], a['published'], a['modified'],
             ld({'@context': SCHEMA, '@graph': graph}) + alt_tags(fam))
    dest = Path(out) / path.strip('/') / 'index.html'
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(h + top + '<main id="main"><div class="w iw-i18n">' + article_inner(a, lang, fam) + '</div></main>' + foot, encoding='utf-8')


def card(a, lang):
    cfg = LANGS[lang]
    path = cfg['list'] + a['slug'] + '/'
    return ('<article><a href="%s"><img src="/assets/editorial/%s" alt="%s" width="1600" height="900" loading="lazy">'
            '<h2>%s</h2></a><p>%s</p><time datetime="%s">%s</time></article>'
            % (path, a['image'], E(a['hero']['alt']), E(a['title']), E(a['dek']), a['published'], cfg['date'](a['_published'])))


def hub_page(lang, articles, out, head0, top, foot, fam_hub):
    cfg = LANGS[lang]
    L = cfg['labels']
    links = [(code, LANG_LABEL[code], fam_hub.get(code)) for code in ('de', 'en', 'es', 'nl')]
    cards = ''.join(card(a, lang) for a in articles)
    if not cards:
        cards = '<p>%s</p>' % L['noscript']
    body = ('<h1>%s</h1><p class="p-lead">%s</p>%s'
            '<p><a class="p-link" href="%s">%s</a> · <a class="p-link" href="%sfeed.xml">RSS</a></p>'
            '<div class="iw-cards">%s</div>'
            % (E(cfg['h1']), E(cfg['home_desc']), switch(lang, links), cfg['list'], L['articles'], cfg['home'], cards))
    graph = {'@context': SCHEMA, '@type': 'CollectionPage', 'name': cfg['home_title'], 'description': cfg['home_desc'],
             'inLanguage': cfg['html_lang'], 'url': BASE + cfg['home']}
    h = head(head0, lang, cfg['home_title'], cfg['home_desc'], BASE + cfg['home'], 'website', None, '', None, None,
             ld(graph) + alt_tags(fam_hub))
    dest = Path(out) / cfg['home'].strip('/') / 'index.html'
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(h + top + '<main id="main"><div class="w iw-i18n">' + body + '</div></main>' + foot, encoding='utf-8')


def list_page(lang, articles, out, head0, top, foot, fam_list):
    cfg = LANGS[lang]
    L = cfg['labels']
    links = [(code, LANG_LABEL[code], fam_list.get(code)) for code in ('de', 'en', 'es', 'nl')]
    cards = ''.join(card(a, lang) for a in articles) or '<p>%s</p>' % L['noscript']
    body = ('<nav class="p-breadcrumb"><a href="%s">%s</a> / %s</nav><h1>%s</h1><p class="p-lead">%s</p>%s'
            '<p><a class="p-link" href="%sfeed.xml">RSS</a></p><div class="iw-cards">%s</div>'
            % (cfg['home'], L['edition'], L['articles'], E(cfg['list_h1']), E(cfg['list_desc']),
               switch(lang, links), cfg['home'], cards))
    graph = {'@context': SCHEMA, '@type': 'CollectionPage', 'name': cfg['list_title'], 'inLanguage': cfg['html_lang'],
             'url': BASE + cfg['list']}
    h = head(head0, lang, cfg['list_title'] + ' | Intelligenz Welt', cfg['list_desc'], BASE + cfg['list'], 'website',
             None, '', None, None, ld(graph) + alt_tags(fam_list))
    dest = Path(out) / cfg['list'].strip('/') / 'index.html'
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(h + top + '<main id="main"><div class="w iw-i18n">' + body + '</div></main>' + foot, encoding='utf-8')


def static_page(pg, lang, out, head0, top, foot, fam):
    cfg = LANGS[lang]
    L = cfg['labels']
    path = pg['path'] if pg['path'].endswith('/') else pg['path'] + '/'
    url = BASE + path
    faq = ''
    if pg.get('faq'):
        faq = ('<h2 id="faq">%s</h2>' % L['faq'] +
               ''.join('<details><summary>%s</summary><p>%s</p></details>' % (E(q['q']), inline(q['a'])) for q in pg['faq']))
    src = ''
    if pg.get('sources'):
        src = ('<h2 id="sources">%s</h2><ol class="iw-src">%s</ol>'
               % (L['sources'], ''.join('<li><a href="%s" rel="noopener" target="_blank">%s</a>%s</li>'
                                        % (E(x['url']), E(x['title']),
                                           (' · ' + E(x['publisher'])) if x.get('publisher') else '')
                                        for x in pg['sources'])))
    inner = ('<article class="iw-i18n-article"><nav class="p-breadcrumb"><a href="%s">%s</a> / %s</nav>'
             '<h1>%s</h1><p class="iw-dek">%s</p>%s%s%s%s<p class="iw-note">%s</p></article>'
             % (cfg['home'], L['edition'], E(pg['title']), E(pg['title']), E(pg['dek']),
                switch(lang, [(code, LANG_LABEL[code], fam.get(code)) for code in ('de', 'en', 'es', 'nl')]),
                body_html(pg), faq, src, L['note']))
    graph = {'@context': SCHEMA, '@type': 'WebPage', 'name': pg['title'], 'description': pg['dek'],
             'inLanguage': cfg['html_lang'], 'url': url}
    if pg.get('de_path'):
        graph['translationOfWork'] = {'@type': 'CreativeWork', 'url': BASE + pg['de_path']}
    extra = ''
    if pg.get('faq'):
        extra = ld({'@context': SCHEMA, '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q['q'], 'acceptedAnswer': {'@type': 'Answer', 'text': q['a']}} for q in pg['faq']]})
    h = head(head0, lang, pg.get('seo_title') or (pg['title'] + ' | Intelligenz Welt'),
             pg.get('seo_desc') or pg['dek'], url, 'article', None, '', None, None, ld(graph) + extra + alt_tags(fam))
    dest = Path(out) / path.strip('/') / 'index.html'
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(h + top + '<main id="main"><div class="w iw-i18n">' + inner + '</div></main>' + foot, encoding='utf-8')


# ---------------------------------------------------------------- hreflang

def alt_tags(fam):
    order = [('de', fam.get('de')), ('de-DE', fam.get('de')), ('de-AT', fam.get('de')), ('de-CH', fam.get('de')),
             ('en', fam.get('en')), ('es', fam.get('es')), ('nl', fam.get('nl')), ('x-default', fam.get('de'))]
    seen, out = set(), []
    for code, url in order:
        if not url or (code, url) in seen:
            continue
        seen.add((code, url))
        out.append('<link rel="alternate" hreflang="%s" href="%s">' % (code, url))
    return ''.join(out)


def set_alternates(file, fam):
    p = Path(file)
    if not p.is_file():
        return False
    t = p.read_text(encoding='utf-8')
    tags = alt_tags(fam)
    if not tags:
        return False
    t2 = re.sub(r'<link rel="alternate" hreflang="[^"]*"[^>]*>', '', t)
    if tags in t2:
        if t2 != t:
            p.write_text(t2, encoding='utf-8')
            return True
        return False
    if '</head>' not in t2:
        return False
    p.write_text(t2.replace('</head>', tags + '</head>', 1), encoding='utf-8')
    return True


# ---------------------------------------------------------------- feeds

def rss_item(a, lang):
    cfg = LANGS[lang]
    url = BASE + cfg['list'] + a['slug'] + '/'
    return ('<item><title>%s</title><link>%s</link><guid isPermaLink="true">%s</guid><description>%s</description>'
            '<pubDate>%s</pubDate><dc:creator>Philipp Paulik</dc:creator>'
            '<media:content url="%s/assets/editorial/%s" medium="image" type="image/jpeg" width="1600" height="900"/></item>'
            % (escape(a['title']), url, url, escape(a['dek']), email.utils.format_datetime(a['_published']),
               BASE, a['image']))


def write_feeds(lang, articles, out):
    cfg = LANGS[lang]
    d = Path(out) / lang
    d.mkdir(parents=True, exist_ok=True)
    items = ''.join('<url><loc>%s</loc><lastmod>%s</lastmod><image:image><image:loc>%s</image:loc>'
                    '<image:title>%s</image:title><image:caption>%s</image:caption></image:image></url>'
                    % (BASE + cfg['list'] + a['slug'] + '/', a['modified'], BASE + '/assets/editorial/' + a['image'],
                       escape(a['title']), escape(a['hero']['alt'])) for a in articles)
    (d / 'sitemap.xml').write_text(
        '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="'
        + IMAGE_NS + '"><url><loc>' + BASE + cfg['home'] + '</loc></url><url><loc>' + BASE + cfg['list'] + '</loc></url>'
        + items + '</urlset>', encoding='utf-8')
    now = datetime.datetime.now(datetime.timezone.utc)
    recent = [a for a in articles if now - datetime.timedelta(days=2) <= a['_published'] <= now][:1000]
    xml = ('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:news="'
           + NEWS_NS + '">')
    for a in recent:
        xml += ('<url><loc>%s</loc><news:news><news:publication><news:name>Intelligenz Welt</news:name>'
                '<news:language>%s</news:language></news:publication><news:publication_date>%s</news:publication_date>'
                '<news:title>%s</news:title></news:news></url>'
                % (BASE + cfg['list'] + a['slug'] + '/', cfg['html_lang'], a['published'], escape(a['title'])))
    (d / 'news-sitemap.xml').write_text(xml + '</urlset>', encoding='utf-8')
    (d / 'feed.xml').write_text(
        '<?xml version="1.0" encoding="UTF-8"?><rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:media="http://search.yahoo.com/mrss/">'
        '<channel><title>Intelligenz Welt (%s)</title><link>%s</link>'
        '<atom:link href="%sfeed.xml" rel="self" type="application/rss+xml"/>'
        '<description>%s</description><language>%s</language>%s</channel></rss>'
        % (cfg['name'], BASE + cfg['home'], BASE + cfg['home'], escape(cfg['home_desc']), cfg['html_lang'],
           ''.join(rss_item(a, lang) for a in articles[:60])), encoding='utf-8')


def patch_registries(out):
    rb = Path(out) / 'robots.txt'
    if rb.is_file():
        r = rb.read_text(encoding='utf-8')
        for lang in EDITIONS:
            line = 'Sitemap: %s/%s/sitemap.xml' % (BASE, lang)
            if line not in r:
                r = r.rstrip('\n') + '\n' + line + '\n'
        rb.write_text(r, encoding='utf-8')
    lp = Path(out) / 'llms.txt'
    if lp.is_file():
        s = lp.read_text(encoding='utf-8')
        add = ''
        for lang in EDITIONS:
            marker = '## %s edition' % LANGS[lang]['name']
            if marker in s:
                continue
            add += '\n%s\n\n- [%s](%s%s): %s\n- [RSS](%s%sfeed.xml)\n' % (
                marker, LANGS[lang]['name'], BASE, LANGS[lang]['home'], LANGS[lang]['home_desc'],
                BASE, LANGS[lang]['home'])
        if add:
            lp.write_text(s.rstrip('\n') + '\n' + add, encoding='utf-8')


# ---------------------------------------------------------------- main

def main(out, now=None):
    out = Path(out)
    head0, top, foot = shell(out)
    published_en = {Path(f).stem for f in glob.glob(str(ROOT / 'content' / 'en' / 'articles' / '*.json'))}
    all_arts, families, rendered = {}, [], 0
    for lang in EDITIONS:
        arts = load(lang, now)
        all_arts[lang] = arts
        for a in arts:
            fam = families_by_source.setdefault(a['source_slug'], {})
            fam['de'] = BASE + DE_ARTICLE % a['source_slug']
            if a['source_slug'] in published_en:
                fam['en'] = BASE + EN_ARTICLE % a['source_slug']
            fam[lang] = BASE + LANGS[lang]['list'] + a['slug'] + '/'
    for lang, arts in all_arts.items():
        fam_hub = {'de': BASE + '/', 'en': BASE + '/en/'}
        fam_list = {'de': BASE + '/artikel/', 'en': BASE + '/en/articles/'}
        for code, cfg in LANGS.items():
            fam_hub[code] = BASE + cfg['home']
            fam_list[code] = BASE + cfg['list']
        for a in arts:
            article_page(a, lang, families_by_source[a['source_slug']], out, head0, top, foot)
            rendered += 1
        hub_page(lang, arts, out, head0, top, foot, fam_hub)
        list_page(lang, arts, out, head0, top, foot, fam_list)
        for pg in []:
            fam = {'de': (BASE + pg['de_path']) if pg.get('de_path') else None}
            fam[lang] = BASE + pg['path']
            static_page(pg, lang, out, head0, top, foot, fam)
            if pg.get('de_path'):
                set_alternates(out / pg['de_path'].strip('/') / 'index.html', fam)
            rendered += 1
        write_feeds(lang, arts, out)
    for lang in PAGE_LANGS:
        for pg in load_pages(lang):
            fam = {'de': (BASE + pg['de_path']) if pg.get('de_path') else None}
            fam[lang] = BASE + pg['path']
            if lang == 'en' and pg.get('de_path'):
                fam['de'] = BASE + pg['de_path']
            static_page(pg, lang, out, head0, top, foot, fam)
            if pg.get('de_path'):
                set_alternates(out / pg['de_path'].strip('/') / 'index.html', fam)
            rendered += 1
    # Uebersetzte Einzelseiten (content/<lang>/pages/) in die jeweilige Sitemap aufnehmen.
    try:
        for lang in PAGE_LANGS:
            paths = [pg['path'] for pg in load_pages(lang)]
            sm = Path(out) / lang / 'sitemap.xml'
            if not paths or not sm.exists():
                continue
            xml = sm.read_text(encoding='utf-8')
            add = ''.join('<url><loc>%s%s</loc></url>' % (BASE, q)
                          for q in paths if ('<loc>%s%s</loc>' % (BASE, q)) not in xml)
            if add:
                sm.write_text(xml.replace('</urlset>', add + '</urlset>'), encoding='utf-8')
                print('i18n: %s sitemap um %d Einzelseiten ergaenzt' % (lang, add.count('<url>')))
    except Exception as _e:  # noqa: BLE001
        print('i18n: Sitemap-Ergaenzung fuer Einzelseiten uebersprungen:', _e)

    # hreflang auf allen Mitgliedern der Gruppe (deutsch, englisch, uebersetzt)
    linked = 0
    for source, fam in families_by_source.items():
        for f in (out / 'artikel' / source / 'index.html', out / 'en' / 'articles' / source / 'index.html'):
            if set_alternates(f, fam):
                linked += 1
    for de, en in ((out / 'index.html', out / 'en' / 'index.html'),
                   (out / 'artikel' / 'index.html', out / 'en' / 'articles' / 'index.html')):
        fam = {'de': BASE + ('/' if de.parent == out else '/artikel/'), 'en': BASE + ('/en/' if de.parent == out else '/en/articles/')}
        for code, cfg in LANGS.items():
            fam[code] = BASE + (cfg['home'] if de.parent == out else cfg['list'])
        for f in (de, en):
            if set_alternates(f, fam):
                linked += 1
    # DE<->EN Paare ohne Uebersetzung: nur die beiden Sprachfassungen
    pairs = 0
    for slug in sorted(published_en):
        de = out / 'artikel' / slug / 'index.html'
        en = out / 'en' / 'articles' / slug / 'index.html'
        if slug in families_by_source or not de.is_file() or not en.is_file():
            continue
        fam = {'de': BASE + DE_ARTICLE % slug, 'en': BASE + EN_ARTICLE % slug}
        hit = set_alternates(de, fam)
        hit = set_alternates(en, fam) or hit
        if hit:
            pairs += 1
    patch_registries(out)
    print('i18n: %d pages in %s, hreflang on %d article pages + %d DE/EN pairs'
          % (rendered, ', '.join('/%s/' % l for l in EDITIONS), linked, pairs))


families_by_source = {}

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'site/out')
