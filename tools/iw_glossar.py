#!/usr/bin/env python3
"""Intelligenz Welt: KI-Glossar (/glossar/) aus content/glossar/begriffe.json.

Erzeugt eine Hub-Seite /glossar/ plus je Begriff eine Seite /glossar/<slug>/ mit
Kurzantwort (Antwortblock), Erklaerabschnitten, FAQ (FAQPage-Schema), Quellen,
DefinedTerm-Schema, Brotkrume und Verweisen auf verwandte Begriffe und Ratgeber.

Einbindung in site/build.py (nach build_platform):

    from iw_glossar import emit as emit_glossar
    emit_glossar(page, OUT, BASE)

Haengt die neuen URLs an sitemap.xml und llms.txt und verlinkt das Glossar aus
/wissen/. Idempotent: ein zweiter Lauf ueberschreibt dieselben Dateien.
"""
import html
import json
import os
import re
from pathlib import Path

STAMP = '2026-12-31'
STAMP_LABEL = '31. Dezember 2026'

GROUPS = [
    ('grundlagen', 'Grundlagen', 'Wie ein Sprachmodell Text verarbeitet: Tokens, Kontext, Wahrscheinlichkeiten.'),
    ('modelle', 'Modelle und Training', 'Wie Modelle entstehen, trainiert und kleiner gerechnet werden.'),
    ('anwendung', 'Anwendung und Prompting', 'Wie du Modelle steuerst, ergaenzt und mit Werkzeugen verbindest.'),
    ('sicherheit', 'Sicherheit und Recht', 'Wo KI angreifbar ist und welche Pflichten der EU AI Act nennt.'),
]


def e(s):
    return html.escape(str(s), quote=True)


ANCHOR = re.compile(r'<a href="(/glossar/[a-z0-9-]+/|/wissen/[a-z0-9-]+/|/werkzeuge/[a-z0-9-]+/)">([^<]{1,90})</a>')


def rich(s):
    """Escaped Text, in dem nur interne Verweise auf Glossar, Wissen und Werkzeuge erlaubt sind."""
    parts, last = [], 0
    for m in ANCHOR.finditer(str(s)):
        parts.append(e(str(s)[last:m.start()]))
        parts.append('<a href="%s">%s</a>' % (m.group(1), e(m.group(2))))
        last = m.end()
    parts.append(e(str(s)[last:]))
    return ''.join(parts)


def json_script(obj):
    return json.dumps(obj, ensure_ascii=False).replace('<', '\\u003c')


def load_terms(root):
    src = Path(root) / 'content' / 'glossar' / 'begriffe.json'
    data = json.loads(src.read_text(encoding='utf-8'))
    terms = data['terms'] if isinstance(data, dict) else data
    slugs = [t['slug'] for t in terms]
    if len(slugs) != len(set(slugs)):
        raise ValueError('Glossar: doppelter Slug in begriffe.json')
    known = set(slugs)
    for t in terms:
        if t.get('group') not in {g for g, _, _ in GROUPS}:
            raise ValueError('Glossar: unbekannte Gruppe bei %s' % t['slug'])
        for r in t.get('related', []):
            if r not in known:
                raise ValueError('Glossar: %s verweist auf unbekannten Begriff %s' % (t['slug'], r))
    return terms


def breadcrumb(base, parts):
    entries = [('/', 'Intelligenz Welt')] + parts
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i, 'name': label, 'item': base + path}
        for i, (path, label) in enumerate(entries, 1)]}


def answer_block(text):
    return '<p class="iwl-answer">%s</p>' % e(text)


def term_body(t, by_slug, base):
    related = [by_slug[s] for s in t.get('related', [])]
    rel = ''.join('<li><a href="/glossar/%s/">%s</a>: %s</li>' % (e(r['slug']), e(r['term']), e(r['kurz']))
                  for r in related)
    faq = ''.join('<h3>%s</h3><p>%s</p>' % (e(q['q']), rich(q['a'])) for q in t.get('faq', []))
    secs = ''.join('<section><h2>%s</h2><p>%s</p></section>' % (e(s['h']), rich(s['t'])) for s in t.get('sections', []))
    srcs = ''.join('<li><a href="%s" rel="noopener">%s</a></li>' % (e(s['url']), e(s['label'])) for s in t.get('sources', []))
    pillar = ('<p class="iwl-more">Im Ratgeber weiterlesen: <a href="/wissen/%s/">%s</a></p>'
              % (e(t['pillar']), e(t['pillar_label'])) if t.get('pillar') else '')
    alias = ('<p class="meta">Auch: %s</p>' % e(', '.join(t['aliases']))) if t.get('aliases') else ''
    return ('<main class="w iwl"><article class="art iwl-article">'
            '<nav aria-label="Brotkrumen"><a href="/">Start</a> / <a href="/glossar/">KI-Glossar</a></nav>'
            '<h1>%s</h1>%s<p class="meta">Stand: <time datetime="%s">%s</time></p>'
            '%s<p>%s</p>%s'
            '<section id="faq"><h2>Häufige Fragen zu %s</h2>%s</section>'
            '<section><h2>Quellen</h2><ul>%s</ul></section>'
            '%s'
            '<nav class="iwl-more" aria-label="Verwandte Begriffe"><h2>Verwandte Begriffe</h2><ul>%s</ul></nav>'
            '<p><a href="/glossar/">Alle KI-Begriffe im Glossar</a></p>'
            '</article></main>'
            % (e(t['term']), alias, STAMP, STAMP_LABEL, answer_block(t['kurz']), rich(t['lead']), secs,
               e(t['term']), faq, srcs, pillar, rel))


def hub_body(terms, base):
    groups = ''.join(
        '<section class="iwl-more" id="%s"><h2>%s</h2><p>%s</p><ul>%s</ul></section>' % (
            g, e(label), e(desc),
            ''.join('<li><a href="/glossar/%s/">%s</a>: %s</li>' % (e(t['slug']), e(t['term']), e(t['kurz']))
                    for t in terms if t['group'] == g))
        for g, label, desc in GROUPS)
    return ('<main class="w iwl"><article class="art iwl-article">'
            '<nav aria-label="Brotkrumen"><a href="/">Start</a> / KI-Glossar</nav>'
            '<h1>KI-Glossar: die wichtigsten Begriffe auf Deutsch</h1>'
            '<p class="meta">Stand: <time datetime="%s">%s</time></p>'
            '%s'
            '<p>Jeder Eintrag beginnt mit einer kurzen Antwort und erklaert danach, wo der Begriff in der Praxis auftaucht. '
            'Die Einträge verweisen auf die passenden <a href="/wissen/">Ratgeber</a> und auf die Primärquellen, aus denen die Angaben stammen.</p>'
            '%s'
            '<section><h2>Wie du das Glossar nutzt</h2>'
            '<p>Für den schnellen Einstieg reicht die Kurzantwort oben auf jeder Seite. Wer eine Entscheidung vorbereitet, '
            'liest zusätzlich den Abschnitt zu Kosten, Grenzen und typischen Fehlannahmen. Wo eine Angabe von Anbieter zu Anbieter '
            'abweicht, steht das im Eintrag ausdrücklich da.</p></section>'
            '<nav class="iwl-more" aria-label="Weiterlesen"><h2>Weiterlesen</h2><ul>'
            '<li><a href="/wissen/">KI-Wissen</a>: Ratgeber mit Praxisbeispielen und Quellen</li>'
            '<li><a href="/chatgpt-business/">ChatGPT Business</a>: Pläne, Preise und Grenzen für Unternehmen</li>'
            '<li><a href="/ki-modelle/">KI-Modell-Portraits</a>: Steckbriefe mit Preisen und Messwerten</li>'
            '<li><a href="/ki-plattformen/">KI-Plattformen</a>: Dienste im Porträt</li>'
            '</ul></nav></article></main>'
            % (STAMP, STAMP_LABEL,
               answer_block('Ein KI-Glossar erklärt die Begriffe, die in Nachrichten, Produktseiten und Verträgen zu künstlicher '
                            'Intelligenz auftauchen, in einem Satz und danach ausführlich. Dieses Glossar sammelt %d Begriffe '
                            'von Token bis EU AI Act, jeweils mit Kurzantwort, Einordnung und Quelle.' % len(terms)),
               groups))


def emit(page, out, base, root=None):
    out = Path(out)
    root = Path(root) if root else Path(__file__).resolve().parent.parent
    terms = load_terms(root)
    by_slug = {t['slug']: t for t in terms}
    paths = []

    hub_ld = [
        {'@context': 'https://schema.org', '@type': 'DefinedTermSet', '@id': base + '/glossar/#set',
         'name': 'KI-Glossar von Intelligenz Welt', 'url': base + '/glossar/', 'inLanguage': 'de-DE',
         'description': 'KI-Begriffe auf Deutsch erklärt, mit Kurzantwort, Einordnung und Quellen.',
         'publisher': {'@type': 'Organization', 'name': 'Intelligenz Welt', 'url': base},
         'hasDefinedTerm': [{'@type': 'DefinedTerm', 'name': t['term'], 'url': base + '/glossar/' + t['slug'] + '/'}
                            for t in terms]},
        breadcrumb(base, [('/glossar/', 'KI-Glossar')]),
    ]
    page('/glossar/', 'KI-Glossar: KI-Begriffe von Token bis EU AI Act erklärt | Intelligenz Welt',
         'KI-Glossar mit %d Begriffen auf Deutsch: Kurzantwort, Einordnung und Quellen zu Token, Kontextfenster, '
         'Halluzination, RAG, Fine-Tuning, Quantisierung und mehr.' % len(terms),
         hub_body(terms, base), hub_ld, 'website', act='/glossar/')
    paths.append('/glossar/')

    for t in terms:
        path = '/glossar/%s/' % t['slug']
        ld = [
            {'@context': 'https://schema.org', '@type': 'DefinedTerm', '@id': base + path + '#term',
             'name': t['term'], 'alternateName': t.get('aliases') or None, 'description': t['kurz'],
             'url': base + path, 'inLanguage': 'de-DE',
             'inDefinedTermSet': {'@type': 'DefinedTermSet', '@id': base + '/glossar/#set',
                                  'name': 'KI-Glossar von Intelligenz Welt', 'url': base + '/glossar/'}},
            {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
                {'@type': 'Question', 'name': q['q'],
                 'acceptedAnswer': {'@type': 'Answer', 'text': q['a']}} for q in t.get('faq', [])]},
            breadcrumb(base, [('/glossar/', 'KI-Glossar'), (path, t['term'])]),
        ]
        if not t.get('faq'):
            ld = [ld[0], ld[2]]
        if ld[0]['alternateName'] is None:
            ld[0].pop('alternateName')
        page(path, t['seo_title'], t['description'], term_body(t, by_slug, base), ld, 'article', act='/glossar/')
        paths.append(path)

    _style(out, paths)
    _patch_sitemap(out, base, paths)
    _patch_llms(out, base, terms)
    _patch_wissen(out)
    print('IW Glossar: %d Begriffe' % len(terms))
    return paths


def _style(out, paths):
    """Antwortblock-Kasten aus der KI-Labor-CSS (wird von build_platform nach assets/iw-lab/ kopiert)."""
    link = '<link rel="stylesheet" href="/assets/iw-lab/lab.css">'
    for p in paths:
        f = out / p.strip('/') / 'index.html'
        if not f.exists():
            continue
        h = f.read_text(encoding='utf-8')
        if link in h:
            continue
        f.write_text(h.replace('</head>', link + '</head>', 1), encoding='utf-8')


def _patch_sitemap(out, base, paths):
    sm = out / 'sitemap.xml'
    if not sm.exists():
        return
    xml = sm.read_text(encoding='utf-8')
    add = ''.join('<url><loc>%s%s</loc><lastmod>%s</lastmod></url>' % (base, p, STAMP)
                  for p in paths if '<loc>%s%s</loc>' % (base, p) not in xml)
    if add:
        sm.write_text(xml.replace('</urlset>', add + '</urlset>', 1), encoding='utf-8')


def _patch_llms(out, base, terms):
    inv = out / 'llms.txt'
    if not inv.exists():
        return
    text = inv.read_text(encoding='utf-8')
    if '/glossar/' in text:
        return
    lines = ['', '## KI-Glossar', '',
             '- [KI-Glossar](%s/glossar/): %d Begriffe auf Deutsch, je mit Kurzantwort und Quellen.' % (base, len(terms))]
    lines += ['- [%s](%s/glossar/%s/): %s' % (t['term'], base, t['slug'], t['kurz']) for t in terms]
    inv.write_text(text.rstrip() + '\n' + '\n'.join(lines) + '\n', encoding='utf-8')


def _patch_wissen(out):
    """Verlinkt das Glossar aus dem Wissen-Hub, ohne bestehende Bloecke zu veraendern."""
    p = out / 'wissen' / 'index.html'
    if not p.exists():
        return
    h = p.read_text(encoding='utf-8')
    marker = '<section class="iwl-more" id="glossar-hinweis">'
    if marker in h:
        return
    block = (marker + '<h2>Begriffe nachschlagen</h2>'
             '<p>Was ein Token ist, was ein Kontextfenster begrenzt und wie sich RAG von Fine-Tuning unterscheidet: '
             'das <a href="/glossar/">KI-Glossar</a> erklärt die Begriffe in einem Satz und danach ausführlich.</p></section>')
    if '</main>' not in h:
        return
    p.write_text(h.replace('</main>', block + '</main>', 1), encoding='utf-8')


if __name__ == '__main__':
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    print('Modul wird von site/build.py aufgerufen; kein Standalone-Lauf.')
