#!/usr/bin/env python3
"""Intelligenz Welt: Themenschwerpunkt ChatGPT Business (/chatgpt-business/) und
Unternehmensprofil (/chatgpt-unternehmensprofil/).

Inhalte stehen in content/chatgpt-business/seiten.json, gerendert wird hier:
Antwortblock, Abschnitte mit Absaetzen/Listen/Tabellen, FAQ (FAQPage-Schema),
Quellen, verwandte Seiten, Brotkrume. Der Hub /chatgpt-business/ listet die
Unterseiten und traegt ein ItemList-Schema.

Einbindung in site/build.py (nach build_platform, vor tools/search.py):

    from iw_chatgpt_business import emit as emit_chatgpt_business
    emit_chatgpt_business(page, OUT, BASE)
"""
import html
import json
import re
from pathlib import Path

ANCHOR = re.compile(r'<a href="(/(?:glossar|wissen|artikel|ki-modelle|unternehmen|werkzeuge|chatgpt-business)/[a-z0-9/-]*|/chatgpt-unternehmensprofil/|/tools/)">([^<]{1,90})</a>')
ALLOWED_HREF = re.compile(r'^/(glossar|wissen|artikel|ki-modelle|unternehmen|werkzeuge|tools|chatgpt-business|chatgpt-unternehmensprofil|suche)(/|$)')


def e(s):
    return html.escape(str(s), quote=True)


def rich(s):
    """Escapeter Text, in dem nur interne Verweise als <a> erlaubt sind."""
    s = str(s)
    parts, last = [], 0
    for m in ANCHOR.finditer(s):
        if not ALLOWED_HREF.match(m.group(1)):
            continue
        parts.append(e(s[last:m.start()]))
        parts.append('<a href="%s">%s</a>' % (m.group(1), e(m.group(2))))
        last = m.end()
    parts.append(e(s[last:]))
    return ''.join(parts)


def render_blocks(blocks):
    out = []
    for b in blocks:
        h = '<h2>%s</h2>' % e(b['h']) if b.get('h') else ''
        paras = ''.join('<p>%s</p>' % rich(p) for p in b.get('p', []))
        lst = ''
        if b.get('ul'):
            lst = '<ul>%s</ul>' % ''.join('<li>%s</li>' % rich(x) for x in b['ul'])
        if b.get('ol'):
            lst = '<ol>%s</ol>' % ''.join('<li>%s</li>' % rich(x) for x in b['ol'])
        table = ''
        t = b.get('table')
        if t:
            cap = '<caption>%s</caption>' % e(t['caption']) if t.get('caption') else ''
            head = '<thead><tr>%s</tr></thead>' % ''.join('<th scope="col">%s</th>' % e(c) for c in t['head'])
            rows = ''.join('<tr>%s</tr>' % ''.join('<%s>%s</%s>' % (
                'th' if i == 0 and t.get('row_header') else 'td',
                e(c),
                'th' if i == 0 and t.get('row_header') else 'td') for i, c in enumerate(r)) for r in t['rows'])
            table = ('<div class="iwl-table"><table>%s%s<tbody>%s</tbody></table></div>'
                     % (cap, head, rows))
        out.append('<section>%s%s%s%s</section>' % (h, paras, lst, table))
    return ''.join(out)


def load(root):
    data = json.loads((Path(root) / 'content' / 'chatgpt-business' / 'seiten.json').read_text(encoding='utf-8'))
    pages = data['pages']
    paths = [p['path'] for p in pages]
    if len(paths) != len(set(paths)):
        raise ValueError('ChatGPT-Business: doppelter Pfad in seiten.json')
    if data['hub'] not in paths:
        raise ValueError('ChatGPT-Business: Hub-Pfad fehlt in pages')
    for p in pages:
        for link in re.findall(r'href="([^"]+)"', json.dumps(p, ensure_ascii=False)):
            if link.startswith('/') and link not in paths and not link.startswith(('/glossar/', '/wissen/', '/artikel/', '/ki-modelle/', '/unternehmen/', '/werkzeuge/', '/tools/')):
                raise ValueError('ChatGPT-Business: unbekannter interner Link %s in %s' % (link, p['path']))
    return data


def breadcrumb(base, parts):
    entries = [('/', 'Intelligenz Welt')] + parts
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i, 'name': label, 'item': base + path}
        for i, (path, label) in enumerate(entries, 1)]}


def body_for(p, data, base):
    head = ('<main class="w iwl"><article class="art iwl-article">'
            '<nav aria-label="Brotkrumen"><a href="/">Start</a> / <a href="/chatgpt-business/">ChatGPT Business</a></nav>'
            '<h1>%s</h1><p class="meta">Stand: <time datetime="%s">%s</time></p>'
            '<p class="iwl-answer">%s</p><p>%s</p>'
            % (e(p['h1']), data['stand'], data['stand_label'], rich(p['kurz']), rich(p['lead'])))
    blocks = render_blocks(p['blocks'])
    faq = ''
    if p.get('faq'):
        faq = ('<section id="faq"><h2>Häufige Fragen</h2>%s</section>'
               % ''.join('<h3>%s</h3><p>%s</p>' % (e(q['q']), rich(q['a'])) for q in p['faq']))
    subs = ''
    if p['path'] == data['hub']:
        sub = [x for x in data['pages'] if x['path'] != data['hub']]
        subs = ('<section><h2>Alle Seiten zu ChatGPT für Unternehmen</h2><ul>%s</ul></section>'
                % ''.join('<li><a href="%s">%s</a>: %s</li>' % (e(x['path']), e(x['h1']), rich(x['kurz'])) for x in sub))
    srcs = ('<section><h2>Quellen</h2><ul>%s</ul></section>'
            % ''.join('<li><a href="%s" rel="noopener">%s</a>%s</li>' % (
                e(s['url']), e(s['label']),
                (' <span class="meta">(abgerufen %s)</span>' % e(s['accessed'])) if s.get('accessed') else '')
                for s in p['sources']))
    rel = ''
    if p.get('related'):
        rel = ('<nav class="iwl-more" aria-label="Weiterlesen"><h2>Weiterlesen</h2><ul>%s</ul></nav>'
               % ''.join('<li><a href="%s">%s</a>%s</li>' % (e(r['url']), e(r['label']),
                                                            (': ' + rich(r['note'])) if r.get('note') else '')
                         for r in p['related']))
    tail = ('<p><a href="/chatgpt-business/">Zurück zur Übersicht ChatGPT Business</a></p>'
            if p['path'] != data['hub'] and p['path'].startswith(data['hub']) else '')
    return head + blocks + faq + subs + srcs + rel + tail + '</article></main>'


def emit(page, out, base, root=None):
    out = Path(out)
    root = Path(root) if root else Path(__file__).resolve().parent.parent
    data = load(root)
    paths = []
    for p in data['pages']:
        is_hub = p['path'] == data['hub']
        if is_hub:
            crumbs = [('/chatgpt-business/', 'ChatGPT Business')]
        elif p['path'].startswith(data['hub']):
            crumbs = [('/chatgpt-business/', 'ChatGPT Business'), (p['path'], p['h1'])]
        else:
            crumbs = [(p['path'], p['h1'])]
        ld = []
        if is_hub:
            ld.append({'@context': 'https://schema.org', '@type': 'CollectionPage', '@id': base + p['path'] + '#page',
                       'url': base + p['path'], 'name': p['h1'], 'description': p['description'],
                       'inLanguage': 'de-DE',
                       'publisher': {'@type': 'Organization', 'name': 'Intelligenz Welt', 'url': base},
                       'mainEntity': {'@type': 'ItemList', 'itemListElement': [
                           {'@type': 'ListItem', 'position': i, 'url': base + x['path'], 'name': x['h1']}
                           for i, x in enumerate(data['pages'], 1)]}})
        else:
            ld.append({'@context': 'https://schema.org', '@type': 'Article', '@id': base + p['path'] + '#article',
                       'headline': p['h1'][:110], 'description': p['description'],
                       'datePublished': data['published'], 'dateModified': data['stand'],
                       'inLanguage': 'de-DE', 'mainEntityOfPage': base + p['path'],
                       'author': {'@type': 'Person', 'name': 'Philipp Paulik', 'url': base + '/ueber-uns/'},
                       'publisher': {'@type': 'Organization', 'name': 'Intelligenz Welt', 'url': base}})
        if p.get('faq'):
            ld.append({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
                {'@type': 'Question', 'name': q['q'],
                 'acceptedAnswer': {'@type': 'Answer', 'text': q['a']}} for q in p['faq']]})
        ld.append(breadcrumb(base, crumbs))
        page(p['path'], p['seo_title'], p['description'], body_for(p, data, base), ld,
             'website' if is_hub else 'article', act='/chatgpt-business/')
        paths.append(p['path'])
    _style(out, paths)
    _patch_sitemap(out, base, paths)
    _patch_llms(out, base, data)
    _patch_wissen(out)
    print('IW ChatGPT Business: %d Seiten' % len(paths))
    return paths


def _style(out, paths):
    link = '<link rel="stylesheet" href="/assets/iw-lab/lab.css">'
    for p in paths:
        f = out / p.strip('/') / 'index.html'
        if not f.exists():
            continue
        h = f.read_text(encoding='utf-8')
        if link not in h:
            h = h.replace('</head>', link + '</head>', 1)
        if 'iwl-table-css' not in h:
            h = h.replace('</head>', '<style id="iwl-table-css">.iwl-table{overflow-x:auto;margin:18px 0}'
                                     '.iwl-table table{border-collapse:collapse;width:100%;font-size:15px}'
                                     '.iwl-table caption{text-align:left;font-size:13px;color:var(--mut);padding:0 0 8px}'
                                     '.iwl-table th,.iwl-table td{border-bottom:1px solid var(--line);padding:9px 12px;text-align:left;vertical-align:top}'
                                     '.iwl-table thead th{background:var(--soft);font-weight:600}'
                                     '</style></head>', 1)
        f.write_text(h, encoding='utf-8')


def _patch_sitemap(out, base, paths):
    sm = out / 'sitemap.xml'
    if not sm.exists():
        return
    xml = sm.read_text(encoding='utf-8')
    add = ''.join('<url><loc>%s%s</loc><lastmod>%s</lastmod></url>' % (base, p, '2026-12-31')
                  for p in paths if '<loc>%s%s</loc>' % (base, p) not in xml)
    if add:
        sm.write_text(xml.replace('</urlset>', add + '</urlset>', 1), encoding='utf-8')


def _patch_llms(out, base, data):
    inv = out / 'llms.txt'
    if not inv.exists():
        return
    text = inv.read_text(encoding='utf-8')
    if '/chatgpt-business/' in text:
        return
    lines = ['', '## ChatGPT für Unternehmen', '']
    lines += ['- [%s](%s%s): %s' % (p['h1'], base, p['path'], p['kurz']) for p in data['pages']]
    inv.write_text(text.rstrip() + '\n' + '\n'.join(lines) + '\n', encoding='utf-8')


def _patch_wissen(out):
    """Verweist aus dem Wissen-Hub auf den Schwerpunkt, ohne bestehende Bloecke zu veraendern."""
    p = out / 'wissen' / 'index.html'
    if not p.exists():
        return
    h = p.read_text(encoding='utf-8')
    marker = '<section class="iwl-more" id="chatgpt-business-hinweis">'
    if marker in h or '</main>' not in h:
        return
    block = (marker + '<h2>ChatGPT im Unternehmen</h2><p>Pläne, Preise, Datenschutz und Einführung: '
             'der Schwerpunkt <a href="/chatgpt-business/">ChatGPT Business</a> rechnet die Lizenzkosten durch '
             'und zeigt, was der Business-Plan gegenüber Plus und Enterprise wirklich ändert.</p></section>')
    p.write_text(h.replace('</main>', block + '</main>', 1), encoding='utf-8')


if __name__ == '__main__':
    print('Modul wird von site/build.py aufgerufen; kein Standalone-Lauf.')
