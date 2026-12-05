#!/usr/bin/env python3
"""Idempotent post-pass: empty ad slots + first-party loader on article pages.

Slots stay invisible until the m.* studio (lp.intelligenz-welt.de) has an active campaign.
Usage: ads_slots.py OUT
"""
import pathlib, re, sys

LOADER = '<script async src="https://lp.intelligenz-welt.de/_ads/serve.js"></script>'
SLOT = '<div data-ad-slot="%s"></div>'

def patch(html):
    if 'data-ad-slot' in html or '<article' not in html:
        return None
    a0 = html.find('<article')
    a1 = html.find('</article>', a0)
    if a1 < 0:
        return None
    art = html[a0:a1]
    # bottom
    art_end = SLOT % 'bottom'
    # top: before the facts box, else before the body
    i = art.find('<div class="facts">')
    if i < 0:
        i = art.find('<div class="body">')
    if i < 0:
        return None
    # inline: before the second h2 after the body start
    b = art.find('<div class="body">')
    inline_at = -1
    if b >= 0:
        hs = [m.start() for m in re.finditer(r'<h2[ >]', art[b:])]
        if len(hs) >= 2:
            inline_at = b + hs[1]
    ins = [(i, SLOT % 'top')]
    if inline_at > i:
        ins.append((inline_at, SLOT % 'inline'))
    for pos, s in sorted(ins, reverse=True):
        art = art[:pos] + s + art[pos:]
    art += art_end
    html = html[:a0] + art + html[a1:]
    j = html.rfind('</body>')
    if j < 0:
        return None
    return html[:j] + LOADER + html[j:]

def main(out):
    out = pathlib.Path(out)
    n = 0
    for p in (out / 'artikel').glob('*/index.html'):
        h = p.read_text(encoding='utf-8')
        r = patch(h)
        if r:
            p.write_text(r, encoding='utf-8'); n += 1
    print('ads_slots: %d article pages' % n)

if __name__ == '__main__':
    main(sys.argv[1])
