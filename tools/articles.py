#!/usr/bin/env python3
"""Intelligenz Welt editorial article renderer (post-build step, called at the end of site/build.py).

Input : content/articles/<slug>.json + content/images/<slug>.jpg (1600x900, optional <slug>-800.jpg). Format: docs/EDITORIAL.md
Output: <out>/artikel/<slug>/index.html, <out>/artikel/index.html, <out>/thema/<section>/index.html, <out>/redaktion/index.html,
        <out>/assets/editorial/*, patched sitemap.xml (image entries), news-sitemap.xml (last 48 h), feed.xml, home page, nav.
Invalid articles fail the build with a clear message. Articles with a future "published" are skipped (scheduled).
Usage: python3 tools/articles.py <out-dir>      (stdlib only)"""
import sys, os, re, json, glob, html, shutil, struct, datetime, email.utils

from iw_entity import BASE, PERSON_ID as PID, AUTHOR_URL, organization
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
E = lambda s: html.escape(s or '', quote=True)
SECTIONS = {'news': 'News', 'trends': 'Trends', 'tools': 'Tools', 'modelle': 'Modelle', 'analyse': 'Analyse', 'praxis': 'Praxis', 'ueberblick': 'Überblick',
            'technik-betriebssysteme': 'Betriebssysteme', 'technik-software-office': 'Software und Office',
            'technik-sicherheit-datenschutz': 'Sicherheit und Datenschutz', 'technik-smartphones-tablets': 'Smartphones und Tablets',
            'technik-hardware-heimnetz': 'Hardware und Heimnetz',
            'tools-chatbots-text': 'Chatbots und Text', 'tools-bild-design': 'Bild und Design',
            'tools-video-audio': 'Video und Audio', 'tools-arbeit-produktivitaet': 'Arbeit und Produktivität',
            'tools-code-web': 'Code und Web', 'tools-kostenlos-open-source': 'Kostenlos und Open Source',
            'lernen-ki-grundlagen': 'KI-Grundlagen', 'lernen-prompting': 'Prompting',
            'lernen-schule-studium': 'Schule und Studium', 'lernen-ausbildung-beruf': 'Ausbildung und Beruf',
            'lernen-kreativ': 'Kreativ lernen', 'lernen-programmieren': 'Programmieren lernen',
            'business-bueroalltag': 'KI im Büroalltag', 'business-automatisierung': 'Automatisierung und Workflows',
            'business-marketing-vertrieb': 'Marketing und Vertrieb', 'business-agenturen-kreativ': 'Agenturen und Kreativteams',
            'business-recht-datenschutz': 'Recht, Datenschutz und EU AI Act',
            'business-strategie-einfuehrung': 'Strategie, Kosten und Einführung'}
# Intelligenz Technik (ComputerWissen-Sparte): eigene Rubriken und Artikel-URLs unter /technik/.
TECH_RUBRICS = {'technik-betriebssysteme': 'betriebssysteme', 'technik-software-office': 'software-office',
                'technik-sicherheit-datenschutz': 'sicherheit-datenschutz', 'technik-smartphones-tablets': 'smartphones-tablets',
                'technik-hardware-heimnetz': 'hardware-heimnetz'}
TOOLS_RUBRICS = {'tools-chatbots-text': 'chatbots-text', 'tools-bild-design': 'bild-design',
                 'tools-video-audio': 'video-audio', 'tools-arbeit-produktivitaet': 'arbeit-produktivitaet',
                 'tools-code-web': 'code-web', 'tools-kostenlos-open-source': 'kostenlos-open-source'}
def is_tech(a): return a.get('section') in TECH_RUBRICS
def is_tools(a): return a.get('section') in TOOLS_RUBRICS
LERNEN_RUBRICS = {'lernen-ki-grundlagen': 'ki-grundlagen', 'lernen-prompting': 'prompting',
                  'lernen-schule-studium': 'schule-studium', 'lernen-ausbildung-beruf': 'ausbildung-beruf',
                  'lernen-kreativ': 'kreativ-lernen', 'lernen-programmieren': 'programmieren-lernen'}
BUSINESS_RUBRICS = {'business-bueroalltag': 'bueroalltag', 'business-automatisierung': 'automatisierung',
                    'business-marketing-vertrieb': 'marketing-vertrieb',
                    'business-agenturen-kreativ': 'agenturen-kreativ',
                    'business-recht-datenschutz': 'recht-datenschutz',
                    'business-strategie-einfuehrung': 'strategie-einfuehrung'}
SILO_RUBRICS = {'lernen': LERNEN_RUBRICS, 'business': BUSINESS_RUBRICS}
def silo_of(a):
    for key, rub in SILO_RUBRICS.items():
        if a.get('section') in rub: return key
    return None
def article_path(a):
    if is_tech(a): return '/technik/%s/%s/' % (TECH_RUBRICS[a['section']], a['slug'])
    if is_tools(a): return '/tools/%s/%s/' % (TOOLS_RUBRICS[a['section']], a['slug'])
    k = silo_of(a)
    if k: return '/%s/%s/%s/' % (k, SILO_RUBRICS[k][a['section']], a['slug'])
    return '/artikel/%s/' % a['slug']
def article_url(a): return BASE + article_path(a)
def section_path(section):
    if section in TECH_RUBRICS: return '/technik/%s/' % TECH_RUBRICS[section]
    if section in TOOLS_RUBRICS: return '/tools/%s/' % TOOLS_RUBRICS[section]
    for key, rub in SILO_RUBRICS.items():
        if section in rub: return '/%s/%s/' % (key, rub[section])
    return '/thema/%s/' % section
def brand_name(a):
    if is_tech(a): return 'Intelligenz Technik'
    if is_tools(a): return 'Intelligenz Tools'
    k = silo_of(a)
    if k: return 'Intelligenz ' + k.capitalize()
    return 'Intelligenz Welt'
def tech_org():
    return {'@type': 'NewsMediaOrganization', '@id': BASE + '/technik/#org', 'name': 'Intelligenz Technik',
            'url': BASE + '/technik/', 'logo': {'@type': 'ImageObject', 'url': BASE + '/assets/branding/technik/signet-color-512.png', 'width': 512, 'height': 512},
            'parentOrganization': {'@id': BASE + '/#org'}, 'publishingPrinciples': BASE + '/redaktion/',
            'description': 'ComputerWissen-Sparte von Intelligenz Welt: Windows, Linux, Software, Sicherheit, Smartphones, Hardware und Heimnetz.'}
def tools_org():
    return {'@type': 'NewsMediaOrganization', '@id': BASE + '/tools/#org', 'name': 'Intelligenz Tools',
            'url': BASE + '/tools/', 'parentOrganization': {'@id': BASE + '/#org'},
            'publishingPrinciples': BASE + '/redaktion/',
            'description': 'KI-Tool-Sparte von Intelligenz Welt: Vergleiche, Alternativen und Anleitungen mit Preisstand und Quellen.'}
def silo_org(key):
    name = 'Intelligenz ' + key.capitalize()
    return {'@type': 'NewsMediaOrganization', '@id': BASE + '/' + key + '/#org', 'name': name,
            'url': BASE + '/' + key + '/', 'parentOrganization': {'@id': BASE + '/#org'},
            'publishingPrinciples': BASE + '/redaktion/'}
TYPES = {'news': 'NewsArticle', 'analysis': 'NewsArticle', 'explainer': 'Article'}
NEWS_TYPES = {'news', 'analysis'}
REQ = ['slug', 'title', 'dek', 'section', 'type', 'published', 'modified', 'author', 'tags', 'key_takeaways', 'hero', 'body', 'sources']
MONTHS = ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember']
DISCLOSURE = ('Transparenzhinweis: Dieser Artikel ist ein redaktioneller Beitrag von Philipp Paulik und entstand mit KI-Unterstützung '
              '(Recherche und Textentwurf). Alle Quellen sind unten verlinkt; Zahlen und Aussagen stammen aus diesen Quellen. '
              'Die News-Übersicht auf dieser Seite wird dagegen automatisch aus öffentlichen Feeds aggregiert. '
              '<a href="/transparenz/">So arbeiten wir</a>.')
IMG_AI_NOTE = 'Das Titelbild ist KI-generiert und im Bild entsprechend gekennzeichnet. '
def ai_labeled(h):
    # Sichtbare KI-Kennzeichnung nur, wenn nicht als eigene Illustration gefuehrt (hero.illustrative).
    return bool(h.get('ai_generated')) and not h.get('illustrative')

def photo_credit(d):
    # Frei lizenziertes Foto: credit_author (+Lizenz/Quelle) statt KI-Label. Nur mit ai_generated false.
    if d.get('ai_generated') or not d.get('credit_author'): return None
    return {k: d.get('credit_' + k) for k in ('author', 'license', 'license_url', 'source', 'source_url', 'date')}
def credit_html(pc):
    h = ' · Bild: © %s, <a href="%s" rel="noopener" target="_blank">%s</a>, <a href="%s" rel="noopener" target="_blank">%s</a>' % (E(pc['author']), E(pc['license_url']), E(pc['license']), E(pc['source_url']), E(pc['source']))
    if pc.get('date'): h += ', %s' % E(pc['date'])
    return h
def credit_text(pc):
    t = '© %s, %s, %s' % (pc['author'], pc['license'], pc['source'])
    return t + (', ' + pc['date'] if pc.get('date') else '')
def valid_credit(d, s, where):
    keys = ('author', 'license', 'license_url', 'source', 'source_url', 'date')
    if not any(d.get('credit_' + k) for k in keys): return
    if d.get('ai_generated'): err(s, where + ': credit_* nicht mit ai_generated true')
    for k in ('author', 'license', 'license_url', 'source', 'source_url'):
        if not d.get('credit_' + k): err(s, where + ': credit_%s fehlt' % k)
    for k in ('license_url', 'source_url'):
        if d.get('credit_' + k) and not str(d['credit_' + k]).startswith('https://'): err(s, where + ': credit_%s muss https sein' % k)
def disclosure(hero):
    # KI-Hinweis nur, wenn das Titelbild tatsaechlich KI-generiert ist (hero.ai_generated).
    parts = DISCLOSURE.split('Die News-Übersicht', 1)
    if ai_labeled(hero):
        return parts[0] + IMG_AI_NOTE + 'Die News-Übersicht' + parts[1]
    return DISCLOSURE
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from share import share_block, SHARE_CSS
from article_media import CSS as MEDIA_CSS, POSITIONS, chart_error, chart_html
import mdpages
import report as ireport
CSS = ('<style>.ed .crumbs{font-size:14px;color:var(--mut);margin:0 0 14px}.ed .crumbs a,.ed .byline a,.ed .src a,.ed .more a,.ed .body a,.ed .note a{text-decoration:underline;text-underline-offset:3px}'
       '.ed .byline{color:var(--mut);font-size:14px;margin:6px 0 18px}.ed .byline a{color:var(--fg)}'
       '.ed figure{margin:0 0 22px}.ed figure img{width:100%;height:auto;border-radius:14px;display:block}.ed figcaption{font-size:13px;color:var(--mut);margin-top:8px}'
       '.ed .answer{background:var(--soft);border:1px solid rgba(127,127,127,.28);border-radius:10px;padding:16px 18px;margin:0 0 20px}.ed .answer p{margin:0}'
       '.ed .facts{border:1px solid var(--line);border-radius:12px;padding:14px 18px 6px;margin:0 0 24px}.ed .facts h2{font-size:15px;margin:0 0 8px;text-transform:uppercase;letter-spacing:.05em;color:var(--mut)}.ed .facts li{margin:6px 0}'
       '.ed .src li,.ed .more li,.ed .body li{margin:6px 0}.ed .note{font-size:13px;color:var(--mut);border-top:1px solid var(--line);margin-top:28px;padding-top:14px}'
       '.ed details{border:1px solid var(--line);border-radius:10px;padding:10px 14px;margin:8px 0}.ed summary{cursor:pointer;font-weight:600}'
       '.ed table.data{margin:18px 0}.ed .callout{border:1px solid var(--line);background:var(--soft);border-radius:10px;padding:14px 18px;margin:20px 0}.ed pre{overflow:auto;background:#0b1220;color:#e2e8f0;padding:14px;border-radius:10px;font-size:13px}'
       '.ed .fig img{width:100%;height:auto;border-radius:12px}</style>')

errors = []
def err(slug, m): errors.append('%s: %s' % (slug, m))

def jpeg_size(path):
    d = open(path, 'rb').read()
    if d[:2] != b'\xff\xd8': raise ValueError('not a JPEG')
    i = 2
    while i < len(d):
        if d[i] != 0xFF: i += 1; continue
        m = d[i + 1]
        if m in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack('>HH', d[i + 5:i + 9]); return w, h
        i += 2 + struct.unpack('>H', d[i + 2:i + 4])[0]
    raise ValueError('no SOF')

def de_date(dt, time=True):
    s = '%d. %s %d' % (dt.day, MONTHS[dt.month - 1], dt.year)
    return s + (', %02d:%02d Uhr' % (dt.hour, dt.minute) if time else '')

NSRC = [0]

def _cite(m):
    nums = [int(x) for x in re.findall(r'\d+', m.group(0))]
    if not NSRC[0] or any(n < 1 or n > NSRC[0] for n in nums): return m.group(0)
    link = lambda n: '<a id="@@c%d@@" href="#q%d" aria-label="Quelle %d im Quellenverzeichnis">%d</a>' % (n, n, n, n)
    sep = '\u2013' if (len(nums) == 2 and re.search(r'[\u2013-]', m.group(0))) else ', '
    return '<sup class="cr">[' + sep.join(link(n) for n in nums) + ']</sup>'

def finalize_cites(h):
    """Assign citation ids in document order and add back-links to the source list."""
    ids = {}
    def sub(m):
        n = int(m.group(1)); k = len(ids.setdefault(n, [])) + 1; cid = 'cr%d-%d' % (n, k); ids[n].append(cid); return cid
    h = re.sub(r'@@c(\d+)@@', sub, h)
    def bk(m):
        n = int(m.group(1)); l = ids.get(n, [])
        return ''.join(' <a class="bk" href="#%s" aria-label="Zurück zur Textstelle %d von Quelle %d">\u21a9%s</a>' % (c, k + 1, n, str(k + 1) if len(l) > 1 else '') for k, c in enumerate(l[:6]))
    return re.sub(r'@@BK(\d+)@@', bk, h)

def inline(t):
    t = E(t)
    t = re.sub(r'\[\^(\d+)\]', _cite, t)
    t = re.sub(r'\[(\d+)(?:\s*(?:,|\u2013|-)\s*\d+)*\]', _cite, t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'(?<!\*)\*([^*]+?)\*(?!\*)', r'<em>\1</em>', t)
    t = re.sub(r'\[([^\]]+)\]\((https?://[^)\s]+|/[^)\s]*)\)', lambda m: '<a href="%s"%s>%s</a>' % (m.group(2), '' if m.group(2).startswith('/') else (' rel="sponsored nofollow noopener"' if 'hol.org/go/' in m.group(2) else ' rel="noopener"'), m.group(1)), t)
    return t

def load(now, reserved):
    arts, seen = [], set()
    for p in sorted(glob.glob(os.path.join(ROOT, 'content/articles/*.json'))):
        s0 = os.path.basename(p)[:-5]
        try: a = json.load(open(p, encoding='utf-8'))
        except Exception as e: err(s0, 'invalid JSON: %s' % e); continue
        n0 = len(errors)
        for k in REQ:
            if k not in a: err(s0, 'missing field "%s"' % k)
        if len(errors) > n0: continue
        s = a['slug']
        if s != s0: err(s, 'slug differs from filename')
        if s in seen or s in reserved: err(s, 'slug not unique / collides with an existing article')
        seen.add(s)
        if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', s): err(s, 'slug must be lowercase ascii kebab-case')
        if a['section'] not in SECTIONS: err(s, 'section must be one of %s' % ', '.join(SECTIONS))
        if a['type'] not in TYPES: err(s, 'type must be news|analysis|explainer')
        if len(a['title']) > 110: err(s, 'title longer than 110 chars (%d)' % len(a['title']))
        if not 60 <= len(a['dek']) <= 300: err(s, 'dek must be 60-300 chars (is %d)' % len(a['dek']))
        if len(a['key_takeaways']) < 3: err(s, 'need >=3 key_takeaways')
        if len(a['sources']) < 1: err(s, 'need >=1 source (>=3 preferred)')
        for i, so in enumerate(a['sources']):
            for k in ('title', 'publisher', 'url'):
                if not so.get(k): err(s, 'sources[%d] missing %s' % (i, k))
            if not str(so.get('url', '')).startswith('https://'): err(s, 'sources[%d].url must be https' % i)
        if a['author'] != 'philipp-paulik': err(s, 'author must be philipp-paulik')
        try: pub = datetime.datetime.fromisoformat(a['published']); mod = datetime.datetime.fromisoformat(a['modified'])
        except Exception as e: err(s, 'bad date: %s' % e); continue
        if pub.tzinfo is None or mod.tzinfo is None: err(s, 'dates need a time zone offset, e.g. +02:00'); continue
        if mod < pub: err(s, 'modified before published')
        h = a['hero']
        if not h.get('alt') or not h.get('caption'): err(s, 'hero needs alt and caption')
        valid_credit(h, s, 'hero')
        ip = os.path.join(ROOT, 'content/images/%s.jpg' % s)
        if not os.path.exists(ip): err(s, 'missing content/images/%s.jpg' % s)
        else:
            try:
                wh = jpeg_size(ip)
                if wh != (1600, 900): err(s, 'hero must be 1600x900 (is %dx%d)' % wh)
                if os.path.getsize(ip) > 350 * 1024: err(s, 'hero larger than 350 KB')
            except Exception as e: err(s, 'hero unreadable: %s' % e)
        for b in a['body']:
            if b.get('t') == 'figure':
                if not os.path.exists(os.path.join(ROOT, 'content/images', b.get('file', ''))): err(s, 'missing figure file %s' % b.get('file'))
                if not b.get('alt') or not b.get('caption'): err(s, 'figure needs alt and caption')
                if b.get('align', 'center') not in POSITIONS: err(s, 'figure align must be center, left or right')
                valid_credit(b, s, 'figure')
            elif b.get('t') == 'chart':
                problem = chart_error(b, len(a['sources']))
                if problem: err(s, problem)
            elif b.get('t') not in ('p', 'h2', 'h3', 'ul', 'ol', 'quote', 'table', 'callout', 'code'): err(s, 'unknown block type %r' % b.get('t'))
        if pub > now: print('articles: skip (scheduled)', s); continue
        a['_pub'], a['_mod'] = pub, mod
        arts.append(a)
    arts.sort(key=lambda a: a['_pub'], reverse=True)
    return arts

TOC = [[]]


def slug_id(text):
    s = re.sub(r'<[^>]+>', '', text or '')
    s = (s.lower().replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue').replace('ß', 'ss'))
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    return s[:60] or 'abschnitt'


def body_html(a):
    out = []
    seen = {}
    for b in a['body']:
        t = b['t']
        if t == 'p': out.append('<p>%s</p>' % inline(b['x']))
        elif t in ('h2', 'h3'):
            hid = ''
            if t == 'h2':
                base = slug_id(b['x']); n = seen.get(base, 0) + 1; seen[base] = n
                hid = base if n == 1 else '%s-%d' % (base, n)
                TOC[0].append((hid, b['x']))
                hid = ' id="%s"' % hid
            out.append('<%s%s>%s</%s>' % (t, hid, inline(b['x']), t))
        elif t in ('ul', 'ol'): out.append('<%s>%s</%s>' % (t, ''.join('<li>%s</li>' % inline(i) for i in b['items']), t))
        elif t == 'quote':
            c = ''
            if b.get('cite'): c = '<cite class="qsrc">%s</cite>' % (('<a href="%s" rel="noopener">%s</a>' % (E(b['url']), E(b['cite']))) if b.get('url') else E(b['cite']))
            out.append('<blockquote><p>%s</p>%s</blockquote>' % (inline(b['x']), c))
        elif t == 'table':
            cap = '<caption>%s</caption>' % E(b['caption']) if b.get('caption') else ''
            out.append('<div class="tw"><table class="data">%s<thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (cap, ''.join('<th scope="col">%s</th>' % inline(c) for c in b['head']), ''.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % inline(c) for c in r) for r in b['rows'])))
        elif t == 'callout': out.append('<aside class="callout"><b>%s</b><p>%s</p></aside>' % (E(b.get('title', 'Hinweis')), inline(b['x'])))
        elif t == 'code': out.append('<pre><code>%s</code></pre>' % E(b['x']))
        elif t == 'chart': out.append(chart_html(b, inline, len(a['sources'])))
        elif t == 'figure':
            pos = b.get('align', 'center')
            cls = 'fig' + (' fig-'+pos if pos in ('left', 'right') else '')
            w, h = jpeg_size(os.path.join(ROOT, 'content/images', b['file']))
            cap = E(b['caption']) + (credit_html(photo_credit(b)) if photo_credit(b) else (' · Illustration: KI-generiert' if ai_labeled(b) and 'KI' not in b['caption'] else ''))
            out.append('<figure class="%s"><img src="/assets/editorial/%s" alt="%s" width="%d" height="%d" loading="lazy" decoding="async"><figcaption>%s</figcaption></figure>' % (cls, E(b['file']), E(b['alt']), w, h, cap))
    return '\n'.join(out)

def words(a):
    txt = ' '.join(b.get('x', '') + ' ' + ' '.join(b.get('items', [])) for b in a['body']) + ' ' + ' '.join(a['key_takeaways'])
    return len(re.sub(r'<[^>]+>|[*\[\]()]', ' ', txt).split())

def ld_script(obj): return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace('</', '<\\/') + '</script>'
ORG = organization()

def template(out):
    t = open(os.path.join(out, 'impressum', 'index.html'), encoding='utf-8').read()
    i = t.find('</header>') + len('</header>'); j = t.find('<footer', i)
    if t.startswith('<script>', i) and t.find('</script>', i) < j: i = t.find('</script>', i) + len('</script>')
    return t[:i], t[j:]

def head_for(head, title, desc, url, og_type, img=None, alt='', pub=None, mod=None, extra=''):
    h = re.sub(r'<title>.*?</title>', '', head, flags=re.S)
    for pat in (r'<meta name="description"[^>]*>', r'<link rel="canonical"[^>]*>', r'<meta property="og:(title|description|url|type|image[^"]*)"[^>]*>', r'<meta name="twitter:[^"]*"[^>]*>'):
        h = re.sub(pat, '', h)
    new = ('<title>%s</title><meta name="description" content="%s"><link rel="canonical" href="%s">'
           '<meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s"><meta property="og:type" content="%s">'
           '<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="%s"><meta name="twitter:description" content="%s">') % (E(title), E(desc), url, E(title), E(desc), url, og_type, E(title), E(desc))
    if img:
        new += ('<meta property="og:image" content="%s"><meta property="og:image:width" content="1600"><meta property="og:image:height" content="900"><meta property="og:image:alt" content="%s">'
                '<meta name="twitter:image" content="%s"><meta name="twitter:image:alt" content="%s">') % (img, E(alt), img, E(alt))
    if pub: new += '<meta property="article:published_time" content="%s"><meta property="article:modified_time" content="%s"><meta property="article:author" content="%s"><link rel="author" href="%s">' % (pub, mod or pub, AUTHOR_URL, AUTHOR_URL)
    return h.replace('</head>', new + extra + CSS + '</head>', 1)

def article_page(a, arts, head, foot):
    NSRC[0] = len(a['sources'])
    s, h = a['slug'], a['hero']
    url = article_url(a)
    img_abs = '%s/assets/editorial/%s.jpg' % (BASE, s); img_rel = '/assets/editorial/%s.jpg' % s
    has800 = os.path.exists(os.path.join(ROOT, 'content/images/%s-800.jpg' % s))
    credit = h.get('credit') or ('KI-generiert (%s)' % brand_name(a) if h.get('ai_generated') else '')
    image_ld = {'@type': 'ImageObject', '@id': url + '#image', 'url': img_abs, 'contentUrl': img_abs, 'width': 1600, 'height': 900, 'caption': h['caption'], 'description': h['alt'],
                'creditText': credit, 'creator': {'@type': 'Organization', 'name': brand_name(a)}, 'copyrightNotice': '© %s %s' % (a['published'][:4], brand_name(a)), 'license': BASE + '/redaktion/#bilder', 'acquireLicensePage': BASE + '/kontakt/'}
    if not h.get('ai_generated') and credit.startswith('Foto: '): image_ld['creator'] = {'@type': 'Person', 'name': credit[6:]}; image_ld['copyrightNotice'] = '© %s %s' % (a['published'][:4], credit[6:])
    if h.get('ai_generated'): image_ld['digitalSourceType'] = 'http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia'
    pc = photo_credit(h)
    if pc:
        image_ld['creator'] = {'@type': 'Person', 'name': pc['author']}
        image_ld['creditText'] = credit_text(pc)
        image_ld['license'] = pc['license_url']
        image_ld['acquireLicensePage'] = pc['source_url']
        image_ld['copyrightNotice'] = '© %s %s' % (pc.get('date') or a['published'][:4], pc['author'])
    author = {'@type': 'Person', '@id': PID, 'name': 'Philipp Paulik', 'url': AUTHOR_URL, 'sameAs': ['https://philipp-paulik.de/']}
    graph = [{'@type': TYPES[a['type']], '@id': url + '#article', 'headline': a['title'], 'description': a['dek'], 'image': [image_ld], 'datePublished': a['published'], 'dateModified': a['modified'],
              'author': author, 'publisher': tech_org() if is_tech(a) else (tools_org() if is_tools(a) else (silo_org(silo_of(a)) if silo_of(a) else ORG)), 'mainEntityOfPage': {'@type': 'WebPage', '@id': url}, 'inLanguage': 'de-DE', 'articleSection': SECTIONS[a['section']], 'keywords': ', '.join(a['tags']),
              'wordCount': words(a), 'isAccessibleForFree': True,
              'citation': [{'@type': 'CreativeWork', 'name': x['title'], 'url': x['url'], 'publisher': {'@type': 'Organization', 'name': x['publisher']}} for x in a['sources']]},
             {'@type': 'BreadcrumbList', 'itemListElement': (
                 [{'@type': 'ListItem', 'position': 1, 'name': 'Intelligenz Technik', 'item': BASE + '/technik/'},
                  {'@type': 'ListItem', 'position': 2, 'name': SECTIONS[a['section']], 'item': BASE + section_path(a['section'])},
                  {'@type': 'ListItem', 'position': 3, 'name': a['title'], 'item': url}] if is_tech(a) else
                 [{'@type': 'ListItem', 'position': 1, 'name': 'Intelligenz Tools', 'item': BASE + '/tools/'},
                  {'@type': 'ListItem', 'position': 2, 'name': SECTIONS[a['section']], 'item': BASE + section_path(a['section'])},
                  {'@type': 'ListItem', 'position': 3, 'name': a['title'], 'item': url}] if is_tools(a) else
                 [{'@type': 'ListItem', 'position': 1, 'name': 'Intelligenz Welt', 'item': BASE + '/'},
                  {'@type': 'ListItem', 'position': 2, 'name': SECTIONS[a['section']], 'item': BASE + section_path(a['section'])},
                  {'@type': 'ListItem', 'position': 3, 'name': a['title'], 'item': url}])}]
    xf = os.path.join(ROOT, 'content/jsonld', s + '.jsonld')
    if os.path.exists(xf):
        for n in json.load(open(xf, encoding='utf-8')).get('@graph', []):
            if n.get('@type') == 'ProfilePage': n['dateCreated'], n['dateModified'] = a['published'], a['modified']
            graph.append(n)
    if a.get('faq'):
        graph.append({'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q['q'], 'acceptedAnswer': {'@type': 'Answer', 'text': q['a']}} for q in a['faq']]})
    hh = head_for(head, '%s | %s' % ((a.get('seo_title') or a['title']), brand_name(a)), (a.get('seo_desc') or meta_trunc(a['dek'])), url, 'article', img_abs, h['alt'], a['published'], a['modified'], ld_script({'@context': 'https://schema.org', '@graph': graph}) + ''.join('<meta property="article:tag" content="%s">' % E(t) for t in a['tags']) + '<link rel="alternate" type="application/json" title="Alle Artikel als JSON (API v1)" href="/api/v1/articles.json">')
    rel = [x for x in arts if x['slug'] in a.get('related', [])] or [x for x in arts if x['slug'] != s][:4]
    faq = ('<h2 id="haeufige-fragen">Häufige Fragen</h2>' + ''.join('<details><summary>%s</summary><p>%s</p></details>' % (E(q['q']), inline(q['a'])) for q in a['faq'])) if a.get('faq') else ''
    src = ''.join('<li id="q%d"><a href="%s" rel="noopener" target="_blank">%s</a> (%s%s)@@BK%d@@</li>' % (i + 1, E(x['url']), E(x['title']), E(x['publisher']), (', abgerufen %s' % E(x['accessed'])) if x.get('accessed') else '', i + 1) for i, x in enumerate(a['sources']))
    xr = a.get('external_reading')
    xr = ('<p class="note xr-ext">Weiterlesen (extern): <a href="%s" rel="noopener" target="_blank">%s</a> \u2013 %s</p>' % (E(xr['url']), E(xr['label']), E(xr['note']))) if xr else ''
    more = ('<h2>Weitere Artikel</h2><ul class="more">' + ''.join('<li><a href="%s">%s</a></li>' % (article_path(x), E(x['title'])) for x in rel) + '</ul>') if rel else ''
    hero_cap = E(h['caption']) + (credit_html(photo_credit(h)) if photo_credit(h) else (' · ' + E(h['credit']) if h.get('credit') and not ai_labeled(h) else (' · Illustration: KI-generiert' if ai_labeled(h) and 'KI-generiert' not in h['caption'] else '')))
    mins = max(2, round(words(a) / 200))
    modtxt = (' · aktualisiert <time datetime="%s">%s</time>' % (a['modified'], de_date(a['_mod']))) if a['_mod'] != a['_pub'] else ''
    srcset = ' srcset="/assets/editorial/%s-800.jpg 800w, %s 1600w" sizes="(min-width:1200px) 1010px, (max-width:800px) 100vw, 760px"' % (s, img_rel) if has800 else ''
    facts = ''.join('<li>%s</li>' % inline(k) for k in a['key_takeaways'])
    method = ''
    if a.get('method'): method += '<h2 id="methode">Methode</h2>' + ''.join('<p>%s</p>' % inline(x) for x in ([a['method']] if isinstance(a['method'], str) else a['method']))
    lim = a.get('limitations')
    if isinstance(lim, str): lim = [x for x in lim.split('\n') if x.strip()]
    if lim: method += '<h3>Grenzen</h3>' + (('<p>%s</p>' % inline(lim[0])) if isinstance(a.get('limitations'), str) and len(lim) == 1 else '<ul>%s</ul>' % ''.join('<li>%s</li>' % inline(l) for l in lim))
    TOC[0] = []
    bodyhtml = body_html(a)
    toc = list(TOC[0])
    if a.get('method'): toc.append(('methode', 'Methode'))
    if a.get('faq'): toc.append(('haeufige-fragen', 'Häufige Fragen'))
    toc.append(('quellen', 'Quellen'))
    toc_html = ''.join('<a href="#%s">%s</a>' % (E(i), E(t)) for i, t in toc)
    topic = E((a.get('tags') or [''])[0]) if a.get('tags') else ''
    cue = ('<p class="iwd-cue"><span class="cap">%s</span><span class="topic">%s</span></p>'
           % (E(SECTIONS[a['section']]), topic)) if topic else ('<p class="iwd-cue"><span class="cap">%s</span></p>' % E(SECTIONS[a['section']]))
    nxt = ('<a class="iwd-next" href="%s"><span class="cap">Nächste Geschichte</span><strong>%s</strong></a>'
           % (article_path(rel[0]), E(rel[0]['title']))) if rel else ''
    share_top = share_block(url, a['title'], 'iw', True)
    if is_tech(a):
        crumb = '<a href="/technik/">Intelligenz Technik</a> / <a href="%s">%s</a>' % (section_path(a['section']), SECTIONS[a['section']])
    elif is_tools(a):
        crumb = '<a href="/tools/">Intelligenz Tools</a> / <a href="%s">%s</a>' % (section_path(a['section']), SECTIONS[a['section']])
    elif silo_of(a):
        crumb = '<a href="/%s/">%s</a> / <a href="%s">%s</a>' % (silo_of(a), brand_name(a), section_path(a['section']), SECTIONS[a['section']])
    else:
        crumb = '<a href="/">Intelligenz Welt</a> / <a href="%s">%s</a>' % (section_path(a['section']), SECTIONS[a['section']])
    body = ('<article class="art ed"><nav class="crumbs" aria-label="Breadcrumb">%s</nav>'
            '%s<h1>%s</h1><p class="iwd-dek">%s</p>'
            '<p class="byline">Von <a rel="author" href="%s">Philipp Paulik</a>, Redaktion %s · mit KI-Unterstützung erstellt, redaktionell verantwortet (<a href="/transparenz/">so arbeiten wir</a>) · <time datetime="%s">%s</time>%s · %d Min. Lesezeit</p>'
            '%s<div class="iwd-cols"><aside class="iwd-contents" aria-label="Inhalt"><b>Inhalt</b>%s</aside><div class="iwd-main">'
            '<figure><img src="%s"%s width="1600" height="900" alt="%s" fetchpriority="high" decoding="async"><figcaption>%s</figcaption></figure>'
            '<div class="facts"><h2>Die wichtigsten Fakten</h2><ul>%s</ul></div><div class="body">%s%s</div>%s'
            '<h2 id="quellen">Quellen</h2><ol class="src">%s</ol>%s%s%s%s<p class="note">%s</p>'
            '</div></div></article>') % (
        crumb, cue, E(a['title']), E(a['dek']), AUTHOR_URL, brand_name(a), a['published'], de_date(a['_pub']), modtxt, mins,
        share_top, toc_html,
        img_rel, srcset, E(h['alt']), hero_cap, facts, bodyhtml, method, faq, src, xr, nxt, more, share_block(url, a['title'], 'iw'), disclosure(h))
    if a.get('sponsored'):
        sp = a['sponsored']
        body = body.replace(' Min. Lesezeit</p>', ' Min. Lesezeit</p><aside class="adnote" role="note"><strong>%s</strong> <span>%s</span> <a href="/werbung/">Mehr zur Kennzeichnung</a></aside>' % (E(sp['label']), E(sp['text'])), 1)
    page = finalize_cites(hh + body + foot)
    from quellen import install as source_pills
    return source_pills(page, a['sources'])

CRCSS = 'sup.cr{font-size:.72em;line-height:0;white-space:nowrap}sup.cr a{text-decoration:none;padding:0 .12em;border-radius:3px}sup.cr a:hover,sup.cr a:focus-visible{background:#dbeafe;text-decoration:underline}.ed .src li{scroll-margin-top:90px;padding:2px 6px;margin-left:-6px;border-radius:5px}.ed .src li:target{background:#dbeafe;box-shadow:0 0 0 2px #7fb0ea;animation:qflash 2.2s ease-out}sup.cr a:target{background:#dbeafe;box-shadow:0 0 0 2px #7fb0ea}sup.cr a[id]{scroll-margin-top:120px}.ed .src .bk{margin-left:.5em;font-size:.9em;text-decoration:none;white-space:nowrap}.ed .src .bk:hover,.ed .src .bk:focus-visible{text-decoration:underline}@keyframes qflash{0%{background:#9cc4f2}100%{background:#dbeafe}}@media(prefers-reduced-motion:reduce){.ed .src li:target{animation:none}}'
CSS = CSS.replace('</style>', '.ed figcaption a{color:inherit;text-decoration:underline;text-underline-offset:2px}</style>', 1)
CSS = CSS.replace('</style>', CRCSS + MEDIA_CSS + '</style>', 1)
CSS = CSS.replace('</style>', '.adnote{margin:14px 0;padding:10px 14px;border:1px solid #7fb0ea;background:#eff6ff;border-radius:8px;font-size:.95em;line-height:1.5}.adnote strong{text-transform:uppercase;letter-spacing:.04em;margin-right:.4em}</style>', 1)
CSS = CSS.replace('</style>', SHARE_CSS % ('mut', 'soft', 'ac') + '</style>', 1)

def meta_trunc(t, n=160):
    import re
    t = t.strip()
    if len(t) <= n: return t
    sents = re.findall(r'.+?[.!?](?=\s|$)', t)
    out = ''
    for x in sents:
        c = (out + ' ' + x).strip()
        if len(c) <= n: out = c
        else: break
    if len(out) >= 60: return out
    if sents and len(sents[0]) <= 300: return sents[0].strip()
    c = t[:n]
    k = max(c.rfind(', '), c.rfind('; '), c.rfind(': '))
    if k >= 80: return c[:k].rstrip() + '.'
    return c.rsplit(' ', 1)[0].rstrip(' ,;:.') + '…'

def card(a):
    return ('<a class="card" href="%s"><span class="tag">%s</span><h3>%s</h3><p>%s</p><div class="meta">%s · Philipp Paulik</div></a>' % (article_path(a), ('Anzeige · ' if a.get('sponsored') else '') + E(SECTIONS[a['section']]), E(a['title']), E(a['dek']), de_date(a['_pub'], False)))

def card_img(a, first=False):
    th = '/assets/editorial/%s-800.jpg' % a['slug'] if os.path.exists(os.path.join(ROOT, 'content/images/%s-800.jpg' % a['slug'])) else '/assets/editorial/%s.jpg' % a['slug']
    return ('<a class="card cardi" href="%s"><img src="%s" width="800" height="450" alt="%s" %s decoding="async"><div class="cb"><span class="tag">%s</span><h3>%s</h3><p>%s</p><div class="meta">%s · Philipp Paulik</div></div></a>'
            % (article_path(a), th, E(a['title']), '' if first else 'loading="lazy"', ('Anzeige · ' if a.get('sponsored') else '') + E(SECTIONS[a['section']]), E(a['title']), E(a['dek']), de_date(a['_pub'], False)))

LIST_CSS = ('<style>.w.pl{max-width:1180px;margin:0 auto;padding:0 20px}.pl .tag{align-self:flex-start;width:fit-content}.pl .hero{margin-bottom:0}.chips{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 6px}.chips a{font-size:13px;font-weight:600;padding:6px 13px;border:1px solid var(--line);border-radius:99px;color:var(--fg);background:#fff}.chips a:hover,.chips a.on{background:var(--ac);border-color:var(--ac);color:#fff}'
 '.pl .lead{margin-top:20px}.pl .lead-main h2{font-size:32px}.pl .lead-main .tag,.pl .th .tag,.pl .lead-side .tag{margin-top:2px}'
 '.pl .tgrid.f{margin-top:26px}.pl .th{display:flex;flex-direction:column}.pl .th .dek{font-size:14px;color:var(--mut);margin:0;line-height:1.45}'
 '.pl h2.dh{font-size:15px;letter-spacing:.02em;text-transform:none;margin:34px 0 4px;padding:8px 0;border-bottom:2px solid var(--fg);display:flex;justify-content:space-between}'
 '.pl .dl{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));column-gap:36px}.pl .dl a{display:grid;grid-template-columns:132px minmax(0,1fr);gap:14px;padding:14px 0;border-bottom:1px solid var(--line)}'
 '.pl .dl img{width:132px;height:74px;object-fit:cover;border-radius:8px;display:block;background:var(--soft)}.pl .dl h3{font-size:16px;line-height:1.3;margin:3px 0 2px;letter-spacing:-.01em}.pl .dl a:hover h3{color:var(--ac)}.pl .dl .meta{margin-top:4px}'
 '@media(max-width:800px){.pl .lead-main h2{font-size:25px}.pl .dl{grid-template-columns:1fr}.pl .dl a{grid-template-columns:104px minmax(0,1fr)}.pl .dl img{width:104px;height:64px}.chips{flex-wrap:nowrap;overflow-x:auto;padding-bottom:4px}.chips a{white-space:nowrap}}</style>')

def list_page(title, desc, url, h1, intro, arts, head, foot, crumb=None):
    ld = ld_script({'@context': 'https://schema.org', '@type': 'CollectionPage', '@id': url, 'name': title, 'url': url, 'inLanguage': 'de-DE', 'publisher': ORG,
                    'mainEntity': {'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': article_url(a)} for i, a in enumerate(arts)]}})
    hh = head_for(head, title, desc, url, 'website', extra=ld)
    def tag(a): return '<span class="tag">%s</span>' % (('Anzeige \u00b7 ' if a.get('sponsored') else '') + E(SECTIONS[a['section']]))
    arts = sorted(arts, key=lambda a: a['_pub'], reverse=True)
    secs = sorted({a['section'] for a in arts}, key=lambda k: -sum(1 for a in arts if a['section'] == k))
    cur = url.rstrip('/').rsplit('/', 1)[-1]
    chips = '<nav class="chips" aria-label="Themen"><a href="/artikel/"%s>Alle</a>%s</nav>' % (' class="on"' if cur == 'artikel' else '', ''.join('<a href="%s"%s>%s</a>' % (section_path(k), ' class="on"' if cur == k or cur == TECH_RUBRICS.get(k) else '', E(SECTIONS[k])) for k in secs))
    h = '<div class="w ed pl"><div class="hero"><h1>%s</h1>%s</div>%s' % (h1, ('<p>%s</p>' % intro) if intro else '', chips)
    top, grid, rest = arts[:5], arts[5:14], arts[14:]
    if top:
        l = top[0]
        h += ('<section class="lead" aria-label="Top-Story"><a class="lead-main" href="/artikel/%s/"><img src="%s" width="800" height="450" alt="%s" fetchpriority="high" decoding="async">%s<h2>%s</h2><p>%s</p><div class="meta">%s</div></a><div class="lead-side">'
              % (article_path(l), thumb(l), E(l['hero']['alt']), tag(l), E(l['title']), E(l['dek']), fmt_t(l)))
        for a in top[1:]:
            h += '<a href="%s"><img src="%s" width="104" height="70" alt="%s" loading="lazy" decoding="async"><div>%s<h3>%s</h3><div class="meta">%s</div></div></a>' % (article_path(a), thumb(a), E(a['title']), tag(a), E(a['title']), fmt_t(a))
        h += '</div></section>'
    if grid:
        h += '<div class="tgrid f">'
        for a in grid:
            h += '<a class="th" href="%s"><img src="%s" width="800" height="450" alt="%s" loading="lazy" decoding="async">%s<h3>%s</h3>%s<div class="meta">%s</div></a>' % (article_path(a), thumb(a), E(a['title']), tag(a), E(a['title']), ('<p class="dek">%s</p>' % E(trunc_dek(a['dek']))) if trunc_dek(a['dek']) else '', fmt_t(a))
        h += '</div>'
    day = None
    for a in rest:
        d = de_date(a['_pub'], False)
        if d != day:
            if day is not None: h += '</div>'
            day = d
            h += '<h2 class="dh">%s</h2><div class="dl">' % d
        h += '<a href="%s"><img src="%s" width="132" height="74" alt="%s" loading="lazy" decoding="async"><div>%s<h3>%s</h3><div class="meta">%s</div></div></a>' % (article_path(a), thumb(a), E(a['title']), tag(a), E(a['title']), a['_pub'].strftime('%H:%M') + ' Uhr')
    if day is not None: h += '</div>'
    return hh + LIST_CSS + h + '</div>' + foot

def trunc_dek(t, n=190):
    """Ganze Saetze bis n Zeichen; ist schon der erste Satz laenger, entfaellt der Teaser."""
    t = (t or '').strip()
    out = ''
    for sent in re.findall(r'.+?[.!?](?:\s+|$)', t) or [t]:
        if len((out + sent).strip()) > n: break
        out += sent
    return out.strip()

def redaktion_page(head, foot):
    url = BASE + '/redaktion/'
    hh = head_for(head, 'Redaktionelle Grundsätze | Intelligenz Welt', 'KI-Einsatz, Quellen, Bildrechte, Korrekturen und Unabhängigkeit bei Intelligenz Welt.', url, 'website')
    b = ('<article class="art ed"><h1>Redaktionelle Grundsätze</h1>'
         '<p>Intelligenz Welt wird von Philipp Paulik betrieben und verantwortet (<a href="/impressum/">Impressum</a>, <a href="/redakteur/philipp-paulik/">Autorenprofil</a>, <a href="/kontakt/">Kontakt</a>).</p>'
         '<h2>Zwei Bereiche</h2><p>Die <a href="/news/">KI-News</a> und das Modell-Radar werden automatisch aus öffentlichen Feeds und APIs aggregiert und führen zu den Originalquellen. Die <a href="/artikel/">Artikel</a> sind eigene redaktionelle Beiträge.</p>'
         '<h2 id="ki-einsatz">Einsatz von KI</h2><p>Artikel entstehen mit KI-Unterstützung (Recherche und Textentwurf). Themenauswahl, Quellenprüfung und Veröffentlichung verantwortet Philipp Paulik. Jeder Artikel nennt seine Quellen; Zahlen und Aussagen stammen aus diesen Quellen. Wir erfinden keine Zitate, Zahlen oder Studien und kennzeichnen Unsicherheit im Text.</p>'
         '<h2 id="bildrechte">Bilder</h2><p>Titelbilder sind eigene Illustrationen der Redaktion, die mit KI-Unterstützung entstehen, oder eigene Datengrafiken, erkennbar am Hinweis „Eigene Grafik“. Fotorealistische KI-Bilder kennzeichnen wir zusätzlich als solche. Titelbilder sind Symbolbilder und kein offizielles Material der genannten Unternehmen. Alle Bilder haben einen Alternativtext. Eine Verlinkung mit Quellenangabe (Intelligenz Welt, intelligenz-welt.de) ist erlaubt; für weitere Nutzung bitte per E-Mail anfragen.</p>'
         '<h2>Korrekturen</h2><p>Fehler werden im Artikel korrigiert. Bei inhaltlichen Änderungen setzen wir das Aktualisierungsdatum und vermerken die Korrektur im Text. Hinweise bitte per E-Mail an die Adresse im <a href="/kontakt/">Kontakt</a>.</p>'
         '<h2>Werbung und Unabhängigkeit</h2><p>Intelligenz Welt verkauft derzeit keine Anzeigen und nimmt keine bezahlten Beiträge an. Einzelne Artikel können Affiliate-Links enthalten, bei denen wir eine Provision erhalten können; sie sind am Artikelanfang und direkt am Link als Anzeige bzw. Affiliate-Link gekennzeichnet (<a href=\"/werbung/\">Werbung &amp; Affiliate</a>). Wir nehmen keine Stellung zu parteipolitischen Themen.</p></article>')
    return hh + b + foot

def legal_pages(out, head, foot):
    pages = mdpages.load(os.path.join(ROOT, 'content/pages'))
    for k, pg in pages.items():
        url = '%s/%s/' % (BASE, k)
        hh = head_for(head, pg['title'] + ' | Intelligenz Welt', pg['desc'] or pg['title'], url, 'website')
        b = '<article class="art ed"><h1>%s</h1>%s</article>' % (E(pg['title']), pg['html'])
        os.makedirs(os.path.join(out, k), exist_ok=True)
        open(os.path.join(out, k, 'index.html'), 'w', encoding='utf-8').write(hh + b + foot)
    return list(pages)

LEGAL = []
LEGAL_FOOT_OLD = '<a href="/impressum/">Impressum</a><a href="/datenschutz/">Datenschutz</a>'
LEGAL_FOOT_NEW = '<a href="/transparenz/">KI-Transparenz</a><a href="/redaktion/">Redaktion</a><a href="/korrekturen/">Korrekturen</a><a href="/quellen/">Quellen</a>' + LEGAL_FOOT_OLD
IMPRESSUM_ADD = ('<h2>KI-unterstützte Inhalte</h2><p>Redaktionelle Beiträge dieser Website werden mit Unterstützung von KI-Systemen erstellt und vor Veröffentlichung redaktionell geprüft (siehe <a href="/transparenz/">KI-Transparenz</a>).</p>'
                 '<h2>Streitbeilegung</h2><p>Ich bin nicht bereit und nicht verpflichtet, an Streitbeilegungsverfahren vor einer Verbraucherschlichtungsstelle teilzunehmen.</p>')

def patch_sitemaps(out, arts, sections, now):
    p = os.path.join(out, 'sitemap.xml'); x = open(p, encoding='utf-8').read()
    x = x.replace('http://www.google.com/schemas/image/1.1', 'http://www.google.com/schemas/sitemap-image/1.1')
    if 'xmlns:image=' not in x: x = x.replace('<urlset ', '<urlset xmlns:image="http://www.google.com/schemas/sitemap-image/1.1" ', 1)
    entries = [(BASE + '/artikel/', None, '')] + [('%s/%s/' % (BASE, k), None, '') for k in LEGAL]
    for k in sections: entries.append((BASE + section_path(k), max(a['modified'] for a in arts if a['section'] == k)[:10], ''))
    for a in arts:
        im = '<image:image><image:loc>%s/assets/editorial/%s.jpg</image:loc><image:title>%s</image:title><image:caption>%s</image:caption></image:image>' % (BASE, a['slug'], E(a['title']), E(a['hero']['alt']))
        entries.append((article_url(a), a['modified'], im))
    add = ''
    for u, lm, im in entries:
        x = re.sub(r'<url><loc>' + re.escape(u) + r'</loc>.*?</url>', '', x, flags=re.S)
        lastmod = '<lastmod>%s</lastmod>' % lm if lm else ''
        add += '<url><loc>%s</loc>%s%s</url>' % (u, lastmod, im)
    open(p, 'w', encoding='utf-8').write(x.replace('</urlset>', add + '</urlset>'))
    items = ''
    for a in arts:
        if a['type'] in NEWS_TYPES and now - a['_pub'] <= datetime.timedelta(hours=48):
            items += ('<url><loc>%s</loc><news:news><news:publication><news:name>%s</news:name><news:language>de</news:language></news:publication>'
                      '<news:publication_date>%s</news:publication_date><news:title>%s</news:title></news:news><image:image><image:loc>%s/assets/editorial/%s.jpg</image:loc></image:image></url>') % (article_url(a), brand_name(a), a['published'], E(a['title']), BASE, a['slug'])
    open(os.path.join(out, 'news-sitemap.xml'), 'w', encoding='utf-8').write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:news="http://www.google.com/schemas/sitemap-news/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">' + items + '</urlset>')
    return items.count('<url>')

def patch_feed(out, arts):
    p = os.path.join(out, 'feed.xml')
    if not os.path.exists(p): return
    x = open(p, encoding='utf-8').read(); items = ''
    for a in arts:
        u = article_url(a)
        if '<guid>%s</guid>' % u in x:
            def add_image(m):
                item = m.group(0)
                if '<guid>%s</guid>' % u in item and '<media:content' not in item:
                    item = item.replace('</item>', '<media:content url="%s/assets/editorial/%s.jpg" medium="image"/></item>' % (BASE, a['slug']))
                return item
            x = re.sub(r'<item>.*?</item>', add_image, x, flags=re.S)
            continue
        items += '<item><title>%s</title><link>%s</link><guid>%s</guid><description>%s</description><pubDate>%s</pubDate><author>Philipp Paulik</author><media:content url="%s/assets/editorial/%s.jpg" medium="image"/></item>' % (E(a['title']), u, u, E(a['dek']), email.utils.format_datetime(a['_pub']), BASE, a['slug'])
    if (items or '<media:content' in x) and 'xmlns:media=' not in x:
        x = re.sub(r'<rss\b', '<rss xmlns:media="http://search.yahoo.com/mrss/"', x, count=1)
    x = x.replace('</description><language>de</language>', '</description><language>de</language>' + items, 1)
    open(p, 'w', encoding='utf-8').write(x)


def write_llms(out, arts, sections):
    # llms.txt: optionaler Inhaltsindex nach dem llmstxt.org-Vorschlag, kein Wirkungsversprechen.
    L = ['# Intelligenz Welt', '',
         '> Deutschsprachiges KI-Magazin: KI-News, Modell-Radar und Artikel zu Agenten, Modellen und Strategie. Herausgeber: Philipp Paulik (Bonn). Beiträge entstehen mit KI-Unterstützung und werden redaktionell eingeordnet.', '',
         '## Bereiche', '',
         '- [KI-News](%s/news/): aktuelle KI- und LLM-News auf Deutsch' % BASE,
         '- [Modell-Radar](%s/modelle/): Trending-Modelle von Hugging Face' % BASE,
         '- [Artikel](%s/artikel/): redaktionelle KI-Artikel mit Quellen und Einordnung' % BASE,
         '- [Tagesausgabe](%s/berichte/): tägliche Ausgabe als PDF' % BASE,
         '- [KI-Porträts](%s/ki-modelle/): Steckbriefe zu Modellen und Unternehmen' % BASE,
         '- [Suche](%s/suche/): Volltextsuche über alle Inhalte' % BASE, '',
         '## Themen', '']
    for k in sections:
        L.append('- [%s](%s%s): Artikel zum Thema %s' % (SECTIONS[k], BASE, section_path(k), SECTIONS[k]))
    L += ['', '## Artikel', '']
    for a in arts:
        L.append('- [%s](%s): %s' % (a['title'].replace('[', '(').replace(']', ')'), article_url(a), a.get('dek', '').replace('\n', ' ')))
    open(os.path.join(out, 'llms.txt'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')

def thumb(a): return '/assets/editorial/%s-800.jpg' % a['slug'] if os.path.exists(os.path.join(ROOT, 'content/images/%s-800.jpg' % a['slug'])) else '/assets/editorial/%s.jpg' % a['slug']
def fmt_t(a): return '<time datetime="%s">%s</time>' % (a['published'], de_date(a['_pub']))
HOME_PAGE_SIZE = 12
HOME_FEATURED = 4
HOME_CSS = '<link rel="stylesheet" href="/assets/iw-home.css">'


def home_grid(rows):
    cards = []
    for a in rows:
        url = article_path(a)
        dek = a['dek'] if len(a['dek']) <= 150 else a['dek'][:150].rsplit(' ', 1)[0].rstrip(' ,;:.') + '\u2026'
        cards.append(f'<a class="hp-card" href="{url}"><img src="{thumb(a)}" alt="{E(a["title"])}" width="800" height="450" loading="lazy" decoding="async">'
                     f'<div><div class="iwd-cardtop"><span class="tag">{E(SECTIONS[a["section"]])}</span><span class="meta">{fmt_t(a)}</span></div>'
                     f'<h3>{E(a["title"])}</h3><p class="iwd-dek">{E(dek)}</p></div></a>')
    return '<div class="hp-card-grid">' + ''.join(cards) + '</div>'


def home_archive(rows, num, total, first=False):
    from home_pager import pager
    title = 'Im Magazin' if first else 'Artikel dieser Seite'
    anchor = ' id="archiv"' if first else ''
    head = (f'<section{anchor} aria-labelledby="neueste-artikel"><div class="hp-archive-head">'
            f'<h2 id="neueste-artikel">{title}</h2><a href="/artikel/">Zum Artikelportal \u2197</a></div>')
    if first:
        head += ('<form class="iwd-mag-search" action="/suche/" method="get" role="search">'
                 '<label class="sr" for="magq">Magazin durchsuchen</label>'
                 '<input id="magq" name="q" type="search" placeholder="Modell, Thema oder Begriff \u2026" autocomplete="off">'
                 '<button type="submit">Suchen</button></form>'
                 '<p class="iwd-mag-note">Durchsucht alle eigenen Beitr\u00e4ge und den KI-Pulse.</p>')
    return head + home_grid(rows) + pager(num, total) + '</section>'


def home_news(arts, rows, total):
    lead, side = arts[0], arts[1:HOME_FEATURED]
    def tag(a): return '<span class="tag">%s</span>' % E(SECTIONS[a['section']])
    h = ('<div class="hp-iw">'
         '<div class="hp-masthead"><h1>Intelligenz Welt</h1>'
         '<p>KI-Nachrichten, Modell-Radar und praktische Ratgeber auf Deutsch</p></div>'
         '<section class="hp-feature" aria-label="Aufmacher und aktuelle Meldungen">'
         '<a class="hp-lead" href="/artikel/%s/"><img src="%s" width="800" height="450" alt="%s" fetchpriority="high" decoding="async">'
         '<div class="hp-lead-copy">%s<h2>%s</h2><p>%s</p><div class="meta">Von Philipp Paulik · %s</div></div></a>') % (article_path(lead), thumb(lead), E(lead['hero']['alt']), tag(lead), E(lead['title']), E(lead['dek']), fmt_t(lead))
    if side:
        h += '<aside class="iw-rail-right" aria-label="Auch aktuell"><div class="iw-rail-panel"><div class="hp-brief"><p class="hp-kicker">Auch aktuell</p>'
        for a in side:
            h += '<a href="%s"><div>%s<h3>%s</h3><div class="meta">%s</div></div><img src="%s" width="104" height="59" alt="%s" loading="lazy" decoding="async"></a>' % (article_path(a), tag(a), E(a['title']), fmt_t(a), thumb(a), E(a['title']))
        h += '</div></div></aside>'
    items = [{'@type': 'ListItem', 'position': i+1, 'url': article_url(a), 'name': a['title']} for i, a in enumerate((arts[:HOME_FEATURED] + rows)[:10])]
    return h + '</section><!--iwd-ad-top-->' + home_archive(rows, 1, total, first=True) + '<div id="iwd-media-slot"></div></div>' + ld_script({'@context': 'https://schema.org', '@type': 'ItemList', 'itemListElement': items})


def patch_home(out, arts):
    from home_pager import archive_intro, route, write_pages
    from iw_home_rails import HOME_RAILS_CSS
    f = os.path.join(out, 'index.html')
    if not arts or not os.path.exists(f): return
    arts = sorted([a for a in arts if not is_tech(a) and not is_tools(a) and not silo_of(a)], key=lambda a: a['_pub'], reverse=True)
    if not arts: return
    rest = arts[HOME_FEATURED:]
    chunks = [rest[i:i+HOME_PAGE_SIZE] for i in range(0, len(rest), HOME_PAGE_SIZE)] or [[]]
    t = open(f, encoding='utf-8').read()
    m = re.search(r'<div class="hero">.*?</div>\s*(<div class="stats">.*?</div></div>)\s*(?=<div class="grid">)', t, re.S)
    if not m: raise RuntimeError('Homepage editorial anchor not found')
    t = t[:m.start()] + home_news(arts, chunks[0], len(chunks)) + t[m.end():]
    t = t.replace('<h2 class="sec">Modell-Radar', m.group(1) + '<h2 class="sec">Modell-Radar', 1)
    t = t.replace('</head>', HOME_CSS + HOME_RAILS_CSS + '</head>', 1)
    open(f, 'w', encoding='utf-8').write(t)
    shutil.copyfile(os.path.join(ROOT, 'tools', 'iw_home.css'), os.path.join(out, 'assets', 'iw-home.css'))
    head, foot = template(out)
    def page(n, rows):
        title = f'Artikelarchiv · Seite {n}'
        desc = f'Ältere redaktionelle KI-Artikel von Intelligenz Welt, Seite {n} von {len(chunks)}.'
        top = head_for(head, title + ' | Intelligenz Welt', desc, BASE+route(n), 'website', extra=HOME_CSS)
        intro = archive_intro('Intelligenz Welt', title, desc)
        return top + f'<main class="w hp-iw" id="archiv">{intro}{home_archive(rows, n, len(chunks))}</main>' + foot
    write_pages(out, chunks[1:], page)


def patch_site(out, arts):
    link = '<a class="l" href="/artikel/">Artikel</a>'
    for f in glob.glob(os.path.join(out, '**', '*.html'), recursive=True):
        t = open(f, encoding='utf-8').read(); o = t
        if 'href="/artikel/">Artikel</a>' not in t and '<a class="l" href="/suche/">' in t:
            t = re.sub(r'(<a class="l[^"]*" href="/suche/">)', link + r'\1', t, count=1)
        # Der Redaktion-Link steht im Footer (tools/footer.py). Frueher wurde er hier am ersten
        # Kontakt-Link eingefuegt; auf Seiten mit Kontakt-Link im Text (z. B. /redaktion) landete
        # er damit mitten im Satz. Darum entfaellt die Einfuegung.
        if False:
            sec = '<h2 class="sec" id="neueste-artikel">Neueste Artikel <a href="/artikel/">Alle →</a></h2><div class="cards">' + ''.join(card(a) for a in arts[:6]) + '</div>'
            pass
        if '<a href="/feed.xml">RSS-Feed</a>' in t and '/berichte/">Tagesausgabe' not in t: t = t.replace('<a href="/feed.xml">RSS-Feed</a>', '<a href="/feed.xml">RSS-Feed</a><a href="/berichte/">Tagesausgabe (PDF)</a>', 1)
        if LEGAL_FOOT_OLD in t and '/transparenz/">KI-Transparenz' not in t: t = t.replace(LEGAL_FOOT_OLD, LEGAL_FOOT_NEW, 1)
        if f.endswith(os.path.join('impressum', 'index.html')) and 'Streitbeilegung' not in t: t = t.replace('</article>', IMPRESSUM_ADD + '</article>', 1)
        if t != o: open(f, 'w', encoding='utf-8').write(t)

def main():
    out = sys.argv[1]
    from zoneinfo import ZoneInfo
    now = datetime.datetime.now(ZoneInfo('Europe/Berlin'))
    reserved = set(os.listdir(os.path.join(out, 'artikel'))) if os.path.isdir(os.path.join(out, 'artikel')) else set()
    arts = load(now, {r for r in reserved if not os.path.exists(os.path.join(ROOT, 'content/articles', r + '.json'))})
    if errors:
        print('ARTICLES FAILED:'); [print(' -', e) for e in errors]; sys.exit(1)
    try:
        from PIL import Image as _Im
    except ImportError:
        _Im = None
    for a in arts if _Im else []:
        base = os.path.join(ROOT, 'content/images/%s' % a['slug'])
        if os.path.exists(base + '.jpg') and not os.path.exists(base + '-800.jpg'):
            _Im.open(base + '.jpg').convert('RGB').resize((800, 450), _Im.LANCZOS).save(base + '-800.jpg', quality=82, optimize=True, progressive=True)
    head, foot = template(out)
    ad = os.path.join(out, 'assets', 'editorial'); os.makedirs(ad, exist_ok=True)
    for a in arts:
        s = a['slug']
        for fn in [s + '.jpg', s + '-800.jpg'] + [b['file'] for b in a['body'] if b['t'] == 'figure']:
            src = os.path.join(ROOT, 'content/images', fn)
            if os.path.exists(src): shutil.copy(src, os.path.join(ad, fn))
        d = os.path.join(out, article_path(a).strip('/')); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(article_page(a, arts, head, foot))
    sections = sorted({a['section'] for a in arts})
    if arts:
        os.makedirs(os.path.join(out, 'artikel'), exist_ok=True)
        open(os.path.join(out, 'artikel', 'index.html'), 'w', encoding='utf-8').write(list_page('Artikel: KI-Einordnung von Philipp Paulik | Intelligenz Welt', 'News, Modelle, Tools und Köpfe der KI-Szene mit Quellen und Einordnung: die redaktionellen Artikel von Intelligenz Welt, geprüft von Philipp Paulik.', BASE + '/artikel/', 'Artikel', '', arts, head, foot))
        for k in [k for k in sections if k not in TECH_RUBRICS]:
            d = os.path.join(out, 'thema', k); os.makedirs(d, exist_ok=True)
            open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(list_page('%s | Intelligenz Welt' % SECTIONS[k], 'KI-Artikel zum Thema %s auf Intelligenz Welt.' % SECTIONS[k], '%s/thema/%s/' % (BASE, k), SECTIONS[k], 'Artikel zum Thema %s.' % SECTIONS[k], [a for a in arts if a['section'] == k], head, foot))
    LEGAL[:] = legal_pages(out, head, foot)
    n = patch_sitemaps(out, arts, sections, now) if arts else 0
    patch_feed(out, arts); write_llms(out, arts, sections); patch_site(out, arts)
    branding(out); patch_home(out, arts); og_fallback(out)
    ok = ireport.build(arts, now, out, ROOT, BASE)
    from daily_archive import sync, archive_html
    archive_dates = sync(ROOT, os.path.join(out,'berichte'), 'intelligenz-welt-tagesausgabe.pdf', 'intelligenz-welt-tagesausgabe-', now, archive_today=ok)
    stamp = now.strftime('%d.%m.%Y, %H:%M') + ' Uhr'
    hh = head_for(head, 'Tagesausgabe als PDF | Intelligenz Welt', 'Tägliche Ausgabe als PDF: Meldung des Tages, neueste Artikel, KI-Pulse und Impressum. Kostenlos, druckfreundlich.', BASE + '/berichte/', 'website')
    b = ('<article class="art ed"><h1>Tagesausgabe als PDF</h1><p>Die Tagesausgabe fasst die Meldung des Tages, die neuesten Artikel, aktuelle Schlagzeilen (KI-Pulse) und das Impressum mit Redaktionsschluss zusammen. Hell, druckfreundlich, ohne Tracking.</p>'
         '<p><a href="/berichte/intelligenz-welt-tagesausgabe.pdf" download style="display:inline-block;background:var(--ac);color:#fff;padding:10px 18px;border-radius:10px;text-decoration:none;font-weight:600">PDF herunterladen</a> &nbsp; <a href="/berichte/tagesausgabe.html">Druckansicht im Browser</a></p>'
         '<p>Stand der aktuellen Ausgabe: %s. Die Ausgabe wird automatisch erstellt; Beiträge entstehen mit KI-Unterstützung und werden redaktionell geprüft (<a href="/transparenz/">so arbeiten wir</a>). Schlagzeilen stammen aus öffentlichen Feeds, es werden nur Überschriften mit Quelle gezeigt.</p></article>') % stamp
    from report_landing import build as report_landing
    b = report_landing(ROOT,out,'iw',archive_dates,'intelligenz-welt-tagesausgabe.pdf','intelligenz-welt-tagesausgabe-') + '<script src="/assets/leadwall.js?v=20261207-archive" defer></script>'
    open(os.path.join(out, 'berichte', 'index.html'), 'w', encoding='utf-8').write(hh + b + foot)
    if 'berichte' not in LEGAL:
        LEGAL.append('berichte'); patch_sitemaps(out, arts, sections, now)
    print('articles: %d rendered, %d in news-sitemap' % (len(arts), n))

def branding(out):
    bd = os.path.join(ROOT, 'content/branding')
    if not os.path.isdir(bd): return
    dst = os.path.join(out, 'assets', 'branding'); os.makedirs(dst, exist_ok=True)
    for f in os.listdir(bd):
        src = os.path.join(bd, f)
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(dst, f), dirs_exist_ok=True); continue
        shutil.copy(src, dst)
        if f in ('favicon.ico', 'favicon.svg', 'apple-touch-icon.png'): shutil.copy(src, os.path.join(out, f))

def og_fallback(out):
    src = os.path.join(ROOT, 'content/images/og-default.jpg')
    if not os.path.exists(src): return
    os.makedirs(os.path.join(out, 'assets'), exist_ok=True); shutil.copy(src, os.path.join(out, 'assets', 'og-default.jpg'))
    img = BASE + '/assets/og-default.jpg'
    tags = ('<meta property="og:image" content="%s"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
            '<meta property="og:image:alt" content="Intelligenz Welt: KI-News, Modell-Radar und Artikel auf Deutsch">'
            '<meta name="twitter:image" content="%s">' % (img, img))
    for dp, _, fs in os.walk(out):
        for f in fs:
            if not f.endswith('.html'): continue
            fp = os.path.join(dp, f); t = open(fp, encoding='utf-8').read()
            if 'property="og:image"' in t or 'noindex' in t or '</head>' not in t: continue
            if 'name="twitter:card"' not in t: tags_ = '<meta name="twitter:card" content="summary_large_image">' + tags
            else: tags_ = tags
            open(fp, 'w', encoding='utf-8').write(t.replace('</head>', tags_ + '</head>', 1))

if __name__ == '__main__': main()
