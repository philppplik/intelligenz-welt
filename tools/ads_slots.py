#!/usr/bin/env python3
"""Idempotent post-pass: empty ad slots + first-party loader on content pages.

Slots stay invisible (0 px) until the m.* studio (lp.intelligenz-welt.de) has an active campaign.
Legal/system pages get no slots. Usage: ads_slots.py OUT
"""
import pathlib, re, sys

LOADER = '<script async src="https://lp.intelligenz-welt.de/_ads/serve.js"></script>'
SLOT = '<div data-ad-slot="%s"></div>'
RAIL = '<div class="adrail"><div class="adrail-in">%s</div></div>'
SKIP = {'impressum', 'datenschutz', 'cookies', 'kontakt', 'korrekturen', 'abmelden', 'tagesbericht-anmelden',
        'tagesbericht-bestaetigt', 'berichte', 'suche', 'werben', 'werbung', 'transparenz', 'quellen',
        'redaktion', 'portrait-pdf', 'analysen', 'assets', 'ueber-uns', 'redakteur'}
FOOT = '<footer class="iwf"'
PORTRAIT_WRAPPER = re.compile(r'<div class="w portraits(?: [^"]*)?">')

def insert(html, items):
    """items: list of (pos, slotname); insert back to front."""
    for pos, name in sorted(items, reverse=True):
        html = html[:pos] + (RAIL % (SLOT % name) if name == 'skyscraper' else SLOT % name) + html[pos:]
    return html

def h2s(html, a, b):
    return [m.start() for m in re.finditer(r'<h2[ >]', html[a:b])]

def article_items(html):
    a0 = html.find('<article'); a1 = html.find('</article>', a0)
    if a0 < 0 or a1 < 0:
        return None
    art = html[a0:a1]
    top = art.find('<div class="facts">')
    if top < 0: top = art.find('<div class="body">')
    if top < 0:
        m = re.search(r'</h1>', art)
        top = m.end() if m else -1
    if top < 0:
        return None
    items = [(a0 + top, 'top'), (a1, 'bottom')]
    b = art.find('<div class="body">')
    start = b if b >= 0 else top
    if b >= 0:
        # paragraphs: inline after ~1/3, inline2 after ~2/3, inline3 late in long articles
        end = art.find('<div class="share"', start)
        if end < 0: end = len(art)
        ps = [start + m.end() for m in re.finditer(r'</p>', art[start:end])]
        n = len(ps)
        if n >= 6:
            items.append((a0 + ps[n // 3], 'inline'))
            items.append((a0 + ps[(2 * n) // 3], 'inline2'))
        elif n >= 3:
            items.append((a0 + ps[n // 2], 'inline'))
        if n >= 18: items.append((a0 + ps[(5 * n) // 6], 'inline3'))
    else:
        hs = [start + x for x in h2s(art, start, len(art))]
        if len(hs) >= 2: items.append((a0 + hs[len(hs) // 2], 'inline'))
        if len(hs) >= 6: items.append((a0 + hs[(3 * len(hs)) // 4], 'inline2'))
        elif len(hs) == 1 and hs[0] > top + 400: items.append((a0 + hs[0], 'inline'))
    return items

def portrait_items(html):
    m0 = html.find('<main id="main">'); m1 = html.find('</main>', m0)
    if m0 < 0 or m1 < 0: return None
    h1 = html.find('</h1>', m0)
    top = html.find('<section', h1, m1) if h1 > 0 else -1
    if top < 0: return None
    items = [(top, 'top'), (m1, 'bottom')]
    hs = [top + x for x in h2s(html, top, m1)]
    if len(hs) >= 4: items.append((hs[len(hs) // 2], 'inline'))
    if len(hs) >= 7: items.append((hs[(3 * len(hs)) // 4], 'inline2'))
    return items

def home_items(html):
    f = html.find(FOOT)
    items = []
    marker = html.find('<!--iwd-ad-top-->')
    if marker >= 0:
        items.append((marker + len('<!--iwd-ad-top-->'), 'top'))
    else:
        i = html.find('<section class="hp-feature"')
        if i < 0: i = html.find('<section class="lead"')
        if i < 0: return None
        items.append((i, 'top'))
    j = html.find('<section id="archiv" aria-labelledby="neueste-artikel"')
    if j < 0: j = html.find('<h2 class="sec" id="neueste-artikel"')
    if j > 0: items.append((j, 'inline'))
    k = html.find('<aside>', j if j > 0 else 0)
    if 0 < k < f:
        items.append((k + len('<aside>'), 'sidebar'))
        aend = html.find('</aside>', k)
        if 0 < aend < f: items.append((aend, 'skyscraper'))
    items.append((f, 'bottom'))
    return items

def listing_items(html):
    f = html.find(FOOT)
    if f < 0: return None
    top = -1
    for pat in ('<div class="cards">', '<div class="grid">', '<ul class="feed">', '<table', '<ul class="list'):
        top = html.find(pat)
        if 0 < top < f: break
        top = -1
    if top < 0: return None
    items = [(top, 'top'), (f, 'bottom')]
    hs = [x for x in h2s(html, top, f)]
    if len(hs) >= 3: items.append((top + hs[len(hs) // 2], 'inline'))
    if len(hs) >= 5: items.append((top + hs[(3 * len(hs)) // 4], 'inline2'))
    return items

def patch(html, is_home):
    if 'data-ad-slot' in html or FOOT not in html or '</body>' not in html:
        return None
    items = portrait_items(html) if PORTRAIT_WRAPPER.search(html) else article_items(html) if '<article' in html else (home_items(html) if is_home else listing_items(html))
    if not items:
        return None
    html = insert(html, items)
    j = html.rfind('</body>')
    return html[:j] + LOADER + html[j:]

def main(out):
    out = pathlib.Path(out); n = 0
    for p in sorted(out.rglob('index.html')):
        rel = p.relative_to(out).parts
        if len(rel) > 1 and rel[0] in SKIP: continue
        if len(rel) > 2 and rel[0] == 'en' and rel[1] in SKIP: continue
        h = p.read_text(encoding='utf-8')
        r = patch(h, len(rel) == 1)
        if r: p.write_text(r, encoding='utf-8'); n += 1
    print('ads_slots: %d pages' % n)

if __name__ == '__main__':
    main(sys.argv[1])
