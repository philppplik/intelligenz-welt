"""Unternehmens-Bereiche für Intelligenz Welt (deutsch).

Baut je Anbieter vier Seiten nach dem Muster des Anthropic-Schwerpunkts:
Hub, Modellübersicht, eine Unternehmens-/Finanzseite (IPO, Aktie, Investoren
oder Beschaffung) und FAQ. Inhalte stehen als JSON in content/company-areas/,
damit neue Anbieter ohne Codeänderung dazukommen.

Alle Angaben mit Quelle und Abrufdatum, eigene Rechnungen sind gekennzeichnet.
Wird aus site/build.py nach build_platform gerufen.
"""
import json
from html import escape as e
from pathlib import Path

STAMP = '2026-12-31'
BASE = 'https://intelligenz-welt.de'
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'content' / 'company-areas'
NOTE = ('Alle Angaben mit Abrufdatum 31. Dezember 2026. Preise ohne Steuern und ohne Rabatte; '
        'eigene Rechnungen sind im Text gekennzeichnet. Kurse und Kennzahlen können sich während des Handelstags ändern.')


def quellen(sources, note=None):
    return ('<section class="iwl-more" id="quellen"><h2>Quellen</h2><ol class="iwl-src">'
            + ''.join('<li><a href="%s" rel="noopener">%s</a></li>' % (e(u), e(l)) for l, u in sources)
            + '</ol><p class="iwl-help">%s</p></section>' % e(note or NOTE))


def weiterlesen(items):
    return ('<nav class="iwl-more" aria-label="Weiterlesen"><h2>Weiterlesen</h2><ul>'
            + ''.join('<li><a href="%s">%s</a>%s</li>' % (e(u), e(t), (' – ' + e(d)) if d else '') for u, t, d in items)
            + '</ul></nav>')


def breadcrumb(path, label, hub_path, hub_label):
    items = [('', 'Intelligenz Welt'), ('/unternehmen/', 'Unternehmen')]
    if path != hub_path:
        items.append((hub_path, hub_label))
    items.append((path, label))
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i, 'name': name, 'item': BASE + p} for i, (p, name) in enumerate(items, 1)]}


def faq_ld(pairs):
    return {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in pairs]}


def faq_block(pairs):
    return ('<section id="faq"><h2>Häufige Fragen</h2>'
            + ''.join('<h3>%s</h3><p>%s</p>' % (e(q), a) for q, a in pairs) + '</section>')


def table(caption, heads, rows):
    head = ''.join('<th>%s</th>' % e(h) for h in heads)
    body = ''.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % cell for cell in row) for row in rows)
    return ('<div class="tw"><table><caption>%s</caption><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'
            % (e(caption), head, body))


def facts_table(caption, rows):
    body = ''.join('<tr><th scope="row">%s</th><td>%s</td></tr>' % (e(k), v) for k, v in rows)
    return ('<div class="tw"><table class="iwl-facts"><caption>%s</caption><tbody>%s</tbody></table></div>'
            % (e(caption), body))


def sections_html(secs):
    out = []
    for s in secs:
        part = ['<section id="%s"><h2>%s</h2>' % (e(s['id']), e(s['h']))]
        part += [x if x.lstrip().startswith('<') else '<p>%s</p>' % x for x in s.get('p', [])]
        if s.get('list'):
            part.append('<ul>' + ''.join('<li>%s</li>' % x for x in s['list']) + '</ul>')
        if s.get('table'):
            t = s['table']
            part.append(table(t['caption'], t['heads'], t['rows']))
        if s.get('help'):
            part.append('<p class="iwl-help">%s</p>' % s['help'])
        part.append('</section>')
        out.append(''.join(part))
    return ''.join(out)


def crumb(c, label, path):
    hub_path = c['hub']['path']
    hub_label = c['label']
    if path == hub_path:
        return ('<nav aria-label="Brotkrumen"><a href="/">Start</a> / <a href="/unternehmen/">Unternehmen</a> / %s</nav>'
                % e(hub_label))
    return ('<nav aria-label="Brotkrumen"><a href="/">Start</a> / <a href="/unternehmen/">Unternehmen</a> / '
            '<a href="%s">%s</a> / %s</nav>' % (e(hub_path), e(hub_label), e(label)))


def body_for(c, key, label):
    p = c[key]
    return ('<main class="w iwl"><article class="art iwl-article">'
            + crumb(c, label, p['path'])
            + '<h1>%s</h1><p class="meta">Stand: <time datetime="%s">31. Dezember 2026</time></p>' % (e(p['h1']), STAMP)
            + '<p class="iwl-answer">%s</p>' % p['answer']
            + (facts_table(p.get('facts_caption', c['label'] + ' in Zahlen'), p['facts']) if p.get('facts') else '')
            + sections_html(p.get('sections', []))
            + (faq_block(p['faq']) if p.get('faq') else '')
            + quellen(c['sources'])
            + weiterlesen(p.get('links', c['links']))
            + '</article></main>')


def build(page, out, base=BASE):
    """Emit every company area found in content/company-areas (idempotent)."""
    out = Path(out)
    paths = []
    for f in sorted(DATA.glob('*.json')):
        c = json.loads(f.read_text(encoding='utf-8'))
        for key, label, typ in (('hub', c['label'], 'WebPage'),
                                ('models', 'Modelle', 'Article'),
                                ('business', c['business'].get('crumb', 'Unternehmen'), 'Article'),
                                ('faq', 'FAQ', 'WebPage')):
            p = c[key]
            primary = {'@context': 'https://schema.org', '@type': typ, '@id': base + p['path'] + '#page',
                       'url': base + p['path'], 'name': p['title'], 'description': p['desc'],
                       'inLanguage': 'de-DE', 'dateModified': STAMP,
                       'publisher': {'@type': 'Organization', 'name': 'Intelligenz Welt', 'url': base}}
            if typ == 'Article':
                primary.update({'headline': p['title'], 'datePublished': STAMP,
                                'author': {'@type': 'Organization', 'name': 'Intelligenz Welt', 'url': base + '/'},
                                'mainEntityOfPage': {'@type': 'WebPage', '@id': base + p['path']}})
            if key == 'hub':
                primary['about'] = {'@type': 'Organization', 'name': c['org'], 'url': c['org_url']}
            ld = [primary, breadcrumb(p['path'], label, c['hub']['path'], c['label'])]
            if p.get('faq'):
                ld.append(faq_ld(p['faq']))
            page(p['path'], p['title'] + ' | Intelligenz Welt', p['desc'], body_for(c, key, label), ld, typ=typ)
            paths.append(p['path'])
    sm = out / 'sitemap.xml'
    if sm.exists():
        xml = sm.read_text(encoding='utf-8')
        for path in paths:
            xml = xml.replace('<url><loc>%s%s</loc><lastmod>%s</lastmod></url>' % (base, path, STAMP), '')
        xml = xml.replace('</urlset>', ''.join(
            '<url><loc>%s%s</loc><lastmod>%s</lastmod></url>' % (base, path, STAMP) for path in paths) + '</urlset>')
        sm.write_text(xml, encoding='utf-8')
    print('IW Unternehmens-Bereiche: %d Seiten (%s)' % (len(paths), ', '.join(paths)))
    return paths
