"""Sammelband: Alle Unternehmens-Portraits 2026 (IW guide product). Reads content/portraits.json.
Cover: KI-generiertes Hintergrundbild (abgedunkelt), mit sichtbarer KI-Kennzeichnung."""
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import common_pdf
from common_pdf import esc, render, to_pdf, logo_inline, img_b64, impressum_page

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'site', 'src', 'guides', 'files')
os.makedirs(OUT, exist_ok=True)
d = json.load(open(os.path.join(ROOT, 'content', 'portraits.json')))
models, companies, sources, reviewed = d['models'], d['companies'], d['sources'], d['reviewed']
logoman = json.load(open(os.path.join(ROOT, 'content', 'portrait-logos', 'manifest.json')))
cover_img = img_b64(os.path.join(os.path.dirname(__file__), 'cover_firmen_ki.jpg')).replace('image/png', 'image/jpeg')

def logo_html(c):
    asset = (c.get('logo') or {}).get('asset')
    if asset and asset in logoman:
        f = os.path.join(ROOT, 'content', 'portrait-logos', logoman[asset]['file'])
        if os.path.exists(f):
            return '<img class="mlogo" src="%s" alt="%s">' % (img_b64(f), esc(c['logo'].get('label', asset)))
    return '<span class="minit">%s</span>' % esc(c['initials'])

def company_page(c, idx):
    r = c.get('rich') or {}
    keys = []
    def ref(k):
        if not k or k not in sources: return ''
        if k not in keys: keys.append(k)
        return '<sup class="ref">[%d]</sup>' % (keys.index(k) + 1)
    for k in c['sources']:
        if k in sources and k not in keys: keys.append(k)
    h = '<div class="chead">%s<div><div class="eyebrow">%s</div><div class="cname">%s</div></div></div>' % (
        logo_html(c), esc(r.get('eyebrow', 'Unternehmensportrait')), esc(c['name']))
    h += '<p class="headline">%s</p>' % esc(r.get('headline') or c['summary'])
    h += '<p>%s</p>' % esc(r.get('intro') or (c['summary'] + ' ' + c.get('detail', '')))
    if r.get('layers'):
        h += '<div class="layers">%s</div>' % ''.join('<div class="layer"><b>%s</b><span>%s</span></div>' % (esc(a), esc(b)) for a, b in r['layers'])
    if c.get('facts'):
        h += '<div class="facts">%s</div>' % ''.join('<div class="fact"><span>%s</span><b>%s</b>%s</div>' % (esc(f['label']), esc(f['value']), ref(f.get('source'))) for f in c['facts'])
    for s in r.get('sections', []):
        h += '<h3>%s</h3><p>%s %s</p>' % (esc(s[0]), esc(s[1]), ref(s[2] if len(s) > 2 else None))
    if r.get('milestones'):
        h += '<h3>Meilensteine</h3><table><tbody>%s</tbody></table>' % ''.join(
            '<tr><td class="dt">%s</td><td>%s %s</td></tr>' % (esc(m[0]), esc(m[1]), ref(m[2] if len(m) > 2 else None)) for m in r['milestones'])
    if r.get('offerings'):
        h += '<h3>Angebote</h3><ul>%s</ul>' % ''.join('<li><b>%s:</b> %s %s</li>' % (esc(o[0]), esc(o[1]), ref(o[2] if len(o) > 2 else None)) for o in r['offerings'])
    cm = [m for m in models if m['company'] == c['slug']]
    if cm:
        h += '<h3>Modelle im Modell-Radar (%d)</h3><ul class="ml">%s</ul>' % (len(cm), ''.join(
            '<li><b>%s</b>: %s</li>' % (esc(m['name']), esc(m['summary'])) for m in cm))
    if r.get('checks'):
        h += '<div class="merk"><b>Worauf du achten solltest:</b><ul>%s</ul></div>' % ''.join('<li>%s</li>' % esc(x) for x in r['checks'])
    if r.get('faq'):
        h += '<h3>Kurz gefragt</h3>' + ''.join('<p><b>%s</b><br>%s %s</p>' % (esc(q[0]), esc(q[1]), ref(q[2] if len(q) > 2 else None)) for q in r['faq'])
    h += '<div class="warn"><b>Grenzen:</b> %s</div>' % esc(c.get('limits', ''))
    h += '<div class="src"><b>Quellen</b><ol>%s</ol></div>' % ''.join(
        '<li><a href="%s">%s</a> <span class="mut">(abgerufen %s)</span></li>' % (esc(sources[k]['url']), esc(sources[k].get('title') or k), esc(sources[k]['accessed'])) for k in keys)
    return '<div class="company">%s</div>' % h

n_models = len(models)
rows = ''.join('<tr><td><b>%s</b></td><td>%d</td><td class="mut">%s</td></tr>' % (
    esc(c['name']), sum(1 for m in models if m['company'] == c['slug']), esc(c['summary'])) for c in companies)
intro = ('<h2>Über diesen Sammelband</h2>'
 '<p>Dieser Sammelband bündelt die %d Unternehmensportraits aus dem IW-Datenbestand von Intelligenz Welt: '
 'Wer steckt hinter den großen KI-Modellen, wie sind die Anbieter aufgestellt, was bieten sie an und was '
 'ist belegt – und was nur Selbstbeschreibung?</p>'
 '<div class="merk"><b>Merksatz:</b> Ein Unternehmen, ein Produkt und ein Modell sind drei verschiedene Dinge. '
 'Dieser Band trennt sie bewusst.</div>'
 '<h3>So liest du ein Portrait</h3>'
 '<ul><li><b>Einordnung:</b> Kurzprofil und Struktur des Anbieters.</li>'
 '<li><b>Abschnitte &amp; Meilensteine:</b> Aussagen mit Quellenhinweis <sup class="ref">[n]</sup>; die Nummer verweist auf die Quellenliste am Ende des Portraits.</li>'
 '<li><b>Modelle:</b> Alle Modelle des Anbieters aus dem Modell-Radar mit Kurzbeschreibung.</li>'
 '<li><b>Worauf du achten solltest &amp; Grenzen:</b> Was die Quellen nicht belegen.</li></ul>'
 '<div class="warn"><b>Wichtig:</b> Unternehmensangaben ändern sich schnell (Umbenennungen, Strukturen, Produkte). '
 'Maßgeblich ist immer die Anbieterseite. Datenstand der Quellen: %s. Statischer Export, kein Live-Datenblatt. '
 'Keine Anlage-, Rechts- oder Kaufberatung.</div>' % (len(companies), esc(reviewed)))
overview = ('<h2>Übersicht: %d Anbieter</h2><p class="mut">Anzahl der Modelle bezieht sich auf das Modell-Radar von Intelligenz Welt (%d Modelle insgesamt).</p>'
 '<table><thead><tr><th>Anbieter</th><th>Modelle</th><th>Kurzprofil</th></tr></thead><tbody>%s</tbody></table>' % (len(companies), n_models, rows))
pages = [intro, overview] + [company_page(c, i) for i, c in enumerate(companies)]

extra = '''
.cover{position:relative;min-height:268mm;margin-bottom:0;border-bottom:0;display:flex;flex-direction:column;
 background:linear-gradient(rgba(5,12,28,.62),rgba(5,12,28,.80)),url(%s) center/cover no-repeat}
.cover h1{font-size:34pt}
.kibadge{position:absolute;right:15mm;bottom:12mm;background:rgba(0,0,0,.55);color:#fff;border:1px solid rgba(255,255,255,.7);border-radius:5px;padding:1.5mm 3.5mm;font-size:8.5pt;font-weight:700;letter-spacing:.04em}
.cover .spacer{flex:1}
.company{break-before:avoid}
.chead{display:flex;align-items:center;gap:12px;margin-bottom:2mm}
.mlogo{max-width:38mm;max-height:13mm;object-fit:contain}
.minit{display:inline-flex;align-items:center;justify-content:center;width:13mm;height:13mm;background:#eef5fc;color:#1d6bc0;border:1px solid #cfe0f3;border-radius:8px;font-weight:800;font-size:12pt}
.eyebrow{font-size:8pt;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#6b7080}
.cname{font-size:20pt;font-weight:800;color:#093a6a;line-height:1.1}
.headline{font-size:12.5pt;font-weight:700;margin-bottom:2mm}
.layers{display:flex;gap:3mm;margin:3mm 0}
.layer{flex:1;border:1px solid #cfe0f3;background:#eef5fc;border-radius:6px;padding:2mm 3mm;font-size:8.5pt}
.layer b{display:block;color:#093a6a}.layer span{color:#6b7080}
.facts{display:grid;grid-template-columns:1fr 1fr;gap:1mm 4mm;margin:2mm 0}
.fact{border-top:1px solid #eceef4;padding:1mm 0;font-size:8.6pt}
.fact span{display:block;font-size:7.4pt;color:#6b7080}
.ref{font-size:6.5pt;color:#1d6bc0;font-weight:700}
td.dt{white-space:nowrap;font-weight:700;color:#093a6a;width:24mm}
.ml{font-size:8.8pt;columns:1}
''' % cover_img
# cover: add spacer + KI badge via subtitle hack
common_pdf.CSS  # (shared layout)
html_doc = render('Intelligenz Welt', 'PDF-Sammelband · Unternehmensportraits', reviewed,
                  'Alle Unternehmens-Portraits 2026',
                  '%d KI-Anbieter im Portrait: Struktur, Angebote, Meilensteine und Grenzen – mit Quellen und Abrufdaten.' % len(companies),
                  pages, impressum_page('<p>Titelbild: KI-generiert (Bildgenerator), nur als Stimmungsbild, ohne Bezug zu realen Unternehmen. '
                  'Firmenlogos dienen ausschließlich der Identifikation; Markenrechte liegen bei den jeweiligen Inhabern.</p>'),
                  extra, logo_svg=logo_inline(os.path.join(ROOT, 'content', 'branding', 'logo.svg')))
html_doc = html_doc.replace('<div class="testbadge">', '<div class="spacer"></div><div class="testbadge">', 1)
html_doc = html_doc.replace('</div></div><div class="pg">', '</div><div class="kibadge">KI-generiertes Titelbild</div></div><div class="pg">', 1) if False else html_doc
# KI badge: insert before end of cover div (first testbadge closing)
i = html_doc.find('<div class="testbadge">'); j = html_doc.find('</div>', i) + 6
html_doc = html_doc[:j] + '<div class="kibadge">KI-generiert (Titelbild)</div>' + html_doc[j:]
hp = os.path.join(OUT, 'iw-alle-unternehmens-portraits-2026-testversion.html')
pp = os.path.join(OUT, 'iw-alle-unternehmens-portraits-2026-testversion.pdf')
open(hp, 'w').write(html_doc)
to_pdf(hp, pp)
print('OK', pp, os.path.getsize(pp))
