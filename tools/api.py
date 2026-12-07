#!/usr/bin/env python3
"""Intelligenz Welt Partner-API v1 (statische JSON-Dateien zur Build-Zeit). Doku: /api/
Schreibt <out>/api/v1/{articles,articles-no-overview,latest}.json und <out>/api/index.html.
Format v1 eingefroren: Änderungen nur als /api/v2 mit Vorankündigung. Stdlib only.
Usage: python3 tools/api.py <out-dir>"""
import sys, os, json, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import articles as A

SITE = 'Intelligenz Welt'
IDP = 'iw'
FIELDS = ['id', 'title', 'url', 'published', 'updated', 'category', 'kind', 'summary', 'image', 'source']

def entry(a):
    s = a['slug']
    return {
        'id': '%s:%s' % (IDP, s),
        'title': a['title'],
        'url': '%s/artikel/%s/' % (A.BASE, s),
        'published': a['published'],
        'updated': a['modified'],
        'category': a['section'],
        'kind': 'ueberblick' if a['section'] == 'ueberblick' else 'artikel',
        'summary': a['dek'],
        'image': '%s/assets/editorial/%s.jpg' % (A.BASE, s),
        'source': SITE,
    }

def payload(arts, now):
    return {'version': '1', 'site': SITE, 'base': A.BASE,
            'generated_at': now.isoformat(timespec='seconds'),
            'count': len(arts), 'articles': [entry(a) for a in arts]}

def check(p):
    # Frozen-contract self-test: a violation here fails the build.
    for k in ('version', 'site', 'base', 'generated_at', 'count', 'articles'):
        assert k in p, 'payload missing %s' % k
    assert p['count'] == len(p['articles'])
    for e in p['articles']:
        assert list(e.keys()) == FIELDS, 'fields changed: %s' % list(e.keys())
        assert e['id'].startswith(IDP + ':') and e['kind'] in ('artikel', 'ueberblick')
        assert e['url'].startswith('https://') and e['image'].startswith('https://') and e['source'] == SITE
    return p

def write(out, arts, now):
    d = os.path.join(out, 'api', 'v1')
    os.makedirs(d, exist_ok=True)
    noov = [a for a in arts if a['section'] != 'ueberblick']
    for name, payload_ in (('articles', payload(arts, now)),
                           ('articles-no-overview', payload(noov, now)),
                           ('latest', payload(noov[:5], now))):
        with open(os.path.join(d, name + '.json'), 'w', encoding='utf-8') as f:
            json.dump(check(payload_), f, ensure_ascii=False, indent=1)
            f.write('\n')
    return len(arts), len(noov)

def docs_page(out, head, foot):
    rows = ''.join('<tr><td><code>%s</code></td><td>%s</td></tr>' % r for r in [
        ('id', 'Stabile Kennung des Artikels (Format <code>iw:slug</code>). Ändert sich nie, auch nicht bei einer neuen URL.'),
        ('title', 'Titel des Artikels.'),
        ('url', 'Kanonical-URL des Artikels.'),
        ('published', 'Erstveroeffentlichung, ISO 8601 mit Zeitzone.'),
        ('updated', 'Letzte inhaltliche Aktualisierung, ISO 8601 mit Zeitzone.'),
        ('category', 'Rubrik-Schlüssel (z. B. <code>analyse</code>, <code>modelle</code>, <code>ueberblick</code>).'),
        ('kind', '<code>artikel</code> oder <code>ueberblick</code> (Nachrichten-Überblick).'),
        ('summary', 'Kurzbeschreibung (Dek) des Artikels.'),
        ('image', 'Absolute URL des Titelbilds (1600x900).'),
        ('source', 'Herausgeber, hier <code>Intelligenz Welt</code>.'),
    ])
    body = ('<article class="art ed"><h1>Partner-API (JSON)</h1>'
            '<p>Ueber diese Schnittstelle rufen Partner die Artikel von Intelligenz Welt stabil ab - unabhaengig von URL-Mustern. '
            'Die Dateien sind statisch und werden bei jedem Site-Build neu erzeugt. CORS ist offen (<code>Access-Control-Allow-Origin: *</code>), ein API-Schlüssel ist nicht nötig.</p>'
            '<h2>Endpunkte (Version 1, eingefroren)</h2><ul>'
            '<li><code><a href="/api/v1/articles.json">/api/v1/articles.json</a></code> - alle Artikel, neueste zuerst.</li>'
            '<li><code><a href="/api/v1/articles-no-overview.json">/api/v1/articles-no-overview.json</a></code> - ohne die Nachrichten-Überblicke (serverseitig ausgeschlossen).</li>'
            '<li><code><a href="/api/v1/latest.json">/api/v1/latest.json</a></code> - die fünf neuesten Artikel ohne Überblicke, als Dauer-Adresse für "aktuellste Beiträge".</li></ul>'
            '<p>Antwortformat: Objekt mit <code>version</code>, <code>site</code>, <code>base</code>, <code>generated_at</code>, <code>count</code> und dem Array <code>articles</code>.</p>'
            '<h2>Felder je Artikel</h2><table class="data"><thead><tr><th>Feld</th><th>Bedeutung</th></tr></thead><tbody>%s</tbody></table>'
            '<h2>Artikel-Seiten maschinenlesbar finden</h2><p>Jede Artikelseite verweist im <code>head</code> mit einem <code>link</code>-Element (<code>rel="alternate"</code>, <code>type="application/json"</code>) auf die JSON-Liste.</p>'
            '<h2>Stabilitätszusage</h2><p>Version 1 ist eingefroren: Felder, Endpunkte und Formate bleiben unverändert erreichbar. Änderungen erscheinen nur als neue Version unter <code>/api/v2/</code> und werden vorab auf dieser Seite angekündigt; bisherige URLs bleiben bestehen.</p>'
            '<h2>Nutzung</h2><p>Bitte Titel und Quellenangabe "Intelligenz Welt" mit Link zum Originalartikel beibehalten. Die API ist keine Lizenz zur unveränderten Vollübernahme von Texten oder Bildern. Alternativ stehen der <a href="/feed.xml">RSS-Feed</a> und das <a href="/embed-rss-feed/">Einbettungs-Widget</a> zur Verfügung. Die gleiche Schnittstelle bietet das Schwesterprojekt <a href="https://kifachblatt.de/api/">KI Fachblatt</a> an.</p></article>') % rows
    head_, foot_ = head, foot
    hh = A.head_for(head_, 'Partner-API (JSON) | Intelligenz Welt', 'Stabile JSON-Schnittstelle der Artikel von Intelligenz Welt für Partner: /api/v1/articles.json, ohne Überblicke und die fünf neuesten. Version 1 eingefroren, CORS offen.', A.BASE + '/api/', 'website', extra='<link rel="alternate" type="application/json" title="Alle Artikel als JSON (API v1)" href="/api/v1/articles.json">')
    # The v1 directory itself is a partner-facing entry point. Serve the
    # existing docs here as well, retaining /api/ as the canonical URL.
    for directory in (('api',), ('api', 'v1')):
        dest = os.path.join(out, *directory)
        os.makedirs(dest, exist_ok=True)
        with open(os.path.join(dest, 'index.html'), 'w', encoding='utf-8') as f:
            f.write(hh + body + foot_)

def main():
    out = sys.argv[1]
    from zoneinfo import ZoneInfo
    now = datetime.datetime.now(ZoneInfo('Europe/Berlin'))
    arts = A.load(now, set())
    if A.errors:
        print('API FAILED (article validation):'); [print(' -', e) for e in A.errors]; sys.exit(1)
    n, m = write(out, arts, now)
    head, foot = A.template(out)
    docs_page(out, head, foot)
    print('api: %d articles (%d without overviews), 3 endpoints + docs' % (n, m))

if __name__ == '__main__': main()
