#!/usr/bin/env python3
"""Intelligenz Welt: AEO-Nachruestung fuer bestehende Seiten (Post-Pass).

Traegt in bereits gebaute Seiten ein, was Antwortmaschinen und Suchsnippets brauchen:
- Kurzantwort-Block (Klasse iwl-answer) auf Hub-Seiten, die nur eine Einleitung haben
- "Häufige Fragen" samt FAQPage-Schema auf den Wissen-Ratgebern
- BreadcrumbList, wo sie fehlt
- Verweise zwischen den Schwerpunkten (Glossar, ChatGPT Business, Portraits)

Inhalte: content/aeo/seiten.json. Der Pass ist idempotent (Marker data-iw-aeo) und
laeuft in site/build.py direkt vor tools/search.py, damit der Suchindex die neuen
Textabschnitte mitnimmt. Seiten unter /en/ werden nicht angefasst.

Usage: python3 tools/iw_aeo.py <out-dir>
"""
import html
import json
import re
import sys
from pathlib import Path

MARK = 'data-iw-aeo'
SEGMENT_LABELS = {'wissen': 'KI-Wissen', 'glossar': 'KI-Glossar', 'chatgpt-business': 'ChatGPT Business',
                  'ki-modelle': 'KI-Modelle', 'unternehmen': 'Unternehmen', 'ki-plattformen': 'KI-Plattformen',
                  'ki-benchmarks': 'KI-Analysen & Benchmarks', 'tools': 'KI-Tools', 'artikel': 'Artikel'}
BASE = 'https://intelligenz-welt.de'
CSS = ('<style id="iw-aeo-css">.iwl-answer{background:var(--soft,#f1f5f9);border-radius:12px;'
       'padding:15px 20px;margin:18px 0;line-height:1.6}</style>')


def e(s):
    return html.escape(str(s), quote=True)


def rich(s):
    """Escapeter Text mit erlaubten internen Verweisen."""
    s = str(s)
    out, last = [], 0
    for m in re.finditer(r'<a href="(/[a-z0-9/-]*)">([^<]{1,90})</a>', s):
        out.append(e(s[last:m.start()]))
        out.append('<a href="%s">%s</a>' % (m.group(1), e(m.group(2))))
        last = m.end()
    out.append(e(s[last:]))
    return ''.join(out)


def insert_after_intro(h, block):
    """Setzt den Block nach Ueberschrift und erster Absatzgruppe ein."""
    i = h.find('</h1>')
    if i < 0:
        return None
    j = i + len('</h1>')
    para = re.compile(r'\s*<p\b[^>]*>.*?</p>', re.S)
    last = j
    for _ in range(2):
        m = para.match(h, last)
        if not m:
            break
        last = m.end()
    return h[:last] + block + h[last:]


def faq_html(faq, label='Häufige Fragen'):
    items = ''.join('<h3>%s</h3><p>%s</p>' % (e(q['q']), rich(q['a'])) for q in faq)
    return ('<section id="faq" %s="faq"><h2>%s</h2>%s</section>' % (MARK, e(label), items))


def links_html(links):
    items = ''.join('<li><a href="%s">%s</a>%s</li>' % (
        e(l['url']), e(l['label']), (': ' + rich(l['note'])) if l.get('note') else '') for l in links)
    return ('<nav class="iwl-more" %s="links" aria-label="Verwandte Seiten"><h2>Verwandte Seiten</h2><ul>%s</ul></nav>'
            % (MARK, items))


def insert_before_close(h, block):
    for anchor in ('</article>', '</main>'):
        i = h.rfind(anchor)
        if i >= 0:
            return h[:i] + block + h[i:]
    return None


def breadcrumb_ld(path, label):
    parts = [('/', 'Intelligenz Welt')]
    segs = [s for s in path.strip('/').split('/') if s]
    acc = ''
    for s in segs[:-1]:
        acc += '/' + s
        parts.append((acc + '/', SEGMENT_LABELS.get(s, s.replace('-', ' ').title())))
    parts.append((path, label))
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i, 'name': n, 'item': BASE + p} for i, (p, n) in enumerate(parts, 1)]}


def process(path, entry, out):
    f = Path(out) / path.strip('/') / 'index.html'
    if not f.exists():
        return ('fehlt', path)
    h = f.read_text(encoding='utf-8')
    if path.startswith('/en/'):
        return ('uebersprungen', path)
    done = []
    if entry.get('kurz') and 'iwl-answer' not in h:
        block = '<p class="iwl-answer" %s="answer">%s</p>' % (MARK, rich(entry['kurz']))
        new = insert_after_intro(h, block)
        if new:
            h = new
            done.append('antwort')
    if entry.get('faq') and MARK + '="faq"' not in h:
        new = insert_before_close(h, faq_html(entry['faq']))
        if new:
            h = new
            done.append('faq')
        if 'FAQPage' not in h:
            ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
                {'@type': 'Question', 'name': q['q'],
                 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub(r'<[^>]+>', '', q['a'])}} for q in entry['faq']]}
            h = h.replace('</head>', '<script type="application/ld+json">%s</script></head>'
                          % json.dumps(ld, ensure_ascii=False), 1)
            done.append('faq-schema')
    if entry.get('links') and MARK + '="links"' not in h:
        new = insert_before_close(h, links_html(entry['links']))
        if new:
            h = new
            done.append('links')
    if entry.get('crumb') and 'BreadcrumbList' not in h:
        ld = breadcrumb_ld(path, entry['crumb'])
        h = h.replace('</head>', '<script type="application/ld+json">%s</script></head>'
                      % json.dumps(ld, ensure_ascii=False), 1)
        done.append('brotkrume')
    if 'antwort' in done and 'iw-aeo-css' not in h:
        h = h.replace('</head>', CSS + '</head>', 1)
    if done:
        f.write_text(h, encoding='utf-8')
        return ('geaendert', path + ' (' + ', '.join(done) + ')')
    return ('unveraendert', path)


def main(out, root=None):
    root = Path(root) if root else Path(__file__).resolve().parent.parent
    data = json.loads((root / 'content' / 'aeo' / 'seiten.json').read_text(encoding='utf-8'))
    counts = {}
    for entry in data['pages']:
        state, info = process(entry['path'], entry, out)
        counts[state] = counts.get(state, 0) + 1
        print('iw_aeo: %-12s %s' % (state, info))
    print('iw_aeo: %s' % ', '.join('%s=%d' % kv for kv in sorted(counts.items())))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'site/out')
