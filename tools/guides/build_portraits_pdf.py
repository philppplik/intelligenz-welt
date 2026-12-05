"""Sammelband: Alle Modell-Portraits 2026 (IW guide product 1). Reads content/portraits.json."""
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from common_pdf import esc, render, to_pdf, logo_inline, img_b64, impressum_page

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'site', 'src', 'guides', 'files')
os.makedirs(OUT, exist_ok=True)

d = json.load(open(os.path.join(ROOT, 'content', 'portraits.json')))
models = d['models']
companies = {c['slug']: c for c in d['companies']}
sources = d['sources']
reviewed = d['reviewed']
logoman = json.load(open(os.path.join(ROOT, 'content', 'portrait-logos', 'manifest.json')))

def logo_html(x):
    logo = x.get('logo') or {}
    asset = logo.get('asset')
    if asset and asset in logoman:
        f = os.path.join(ROOT, 'content', 'portrait-logos', logoman[asset]['file'])
        if os.path.exists(f):
            return '<img class="mlogo" src="%s" alt="%s">' % (img_b64(f), esc(logo.get('label', asset)))
    return '<span class="minit">%s</span>' % esc(x['initials'])

def model_card(m):
    comp = companies.get(m['company'], {})
    facts = ''.join('<div class="fact"><span>%s</span><b>%s</b></div>' % (esc(f['label']), esc(f['value'])) for f in m.get('facts', []))
    srcs = ''.join('<li><a href="%s">%s</a> <span class="mut">(%s, abgerufen %s)</span></li>'
                   % (esc(sources[k]['url']), esc(sources[k].get('title') or k), esc(sources[k]['url'].split('/')[2] if '://' in sources[k]['url'] else ''), esc(sources[k]['accessed']))
                   for k in m['sources'] if k in sources)
    rich = m.get('rich_model') or {}
    def num(v):
        return isinstance(v,(int,float)) or (isinstance(v,str) and v.replace('.','',1).isdigit())
    price = ''
    if num(rich.get('input')) and num(rich.get('output')):
        price = ('<div class="fact"><span>API-Preis (Anbieter)</span><b>%s&nbsp;$ / %s&nbsp;$ pro 1&nbsp;Mio. Token (Eingabe/Ausgabe)</b></div>'
                 % (esc(rich['input']), esc(rich['output'])))
    ctx = ''
    if rich.get('context') and not any(f['label'].lower().startswith('kontext') for f in m.get('facts',[])):
        ctx = '<div class="fact"><span>Kontextfenster</span><b>%s Token</b></div>' % (esc('{:,}'.format(int(rich['context'])).replace(',', '.')) if str(rich.get('context')).isdigit() else esc(rich.get('context')))
    rows = ''.join('<div class="row"><span>%s</span><p>%s</p></div>' % (a, b) for a, b in [
        ('Zugang', m.get('access', '')), ('Lizenz', m.get('license', '')), ('Grenzen', m.get('limits', ''))] if b)
    return ('<div class="mcard"><div class="mhead">%s<div><div class="mname">%s</div>'
            '<div class="mcomp">%s</div></div></div>'
            '<p class="msum">%s</p><p class="mdet">%s</p>'
            '<div class="facts">%s%s%s</div>%s'
            '<div class="src"><b>Quellen</b><ol>%s</ol></div></div>'
            % (logo_html(m), esc(m['name']), esc(comp.get('name', m['company'])),
               esc(m['summary']), esc(m.get('detail', '')), facts, price, ctx, rows, srcs))

# Cover + intro page
intro = ('<h2>Über diesen Sammelband</h2>'
 '<p>Dieser Sammelband bündelt alle %d Modell-Steckbriefe aus dem Modell-Radar von Intelligenz Welt: '
 'Stärken, Kosten, Zugänge und Einsatzzwecke – zum Durchblättern und offline Vergleichen.</p>'
 '<div class="merk"><b>Merksatz:</b> Ein Steckbrief ersetzt keinen Praxistest. Er sagt dir, was der '
 'Anbieter dokumentiert hat – nicht, ob das Modell zu deinem Projekt passt.</div>'
 '<h3>So liest du einen Steckbrief</h3>'
 '<ul><li><b>Kurz &amp; Detail:</b> Wofür das Modell gedacht ist und was die Quelle dazu sagt.</li>'
 '<li><b>Fakten:</b> Nur Angaben, die in einer verlinkten Quelle stehen – mit Abrufdatum.</li>'
 '<li><b>API-Preis:</b> Anbieterangabe in US-Dollar pro 1 Million Token, Eingabe und Ausgabe getrennt. '
 'Token sind Recheneinheiten aus Textstücken; ein Token sind grob ¾ Wort.</li>'
 '<li><b>Kontextfenster:</b> Wie viel Text das Modell gleichzeitig „sehen“ kann.</li></ul>'
 '<div class="warn"><b>Wichtig:</b> Preise, Zugänge und Modellversionen ändern sich schnell. '
 'Maßgeblich ist immer die Anbieterseite. Quellenstand dieser Sammlung: %s. '
 'Statischer Export, kein Live-Datenblatt.</div>' % (len(models), esc(reviewed)))

# Comparison table page(s): models with rich price/context data
def _num(v):
    return isinstance(v,(int,float)) or (isinstance(v,str) and v.replace('.','',1).isdigit())
rich_models = [m for m in models if _num((m.get('rich_model') or {}).get('input')) and _num((m.get('rich_model') or {}).get('output'))]
rows = ''.join('<tr><td><b>%s</b><br><span class="mut">%s</span></td><td>%s&nbsp;$</td><td>%s&nbsp;$</td><td>%s</td></tr>'
               % (esc(m['name']), esc(companies.get(m['company'], {}).get('name', '')),
                  esc(m['rich_model']['input']), esc(m['rich_model']['output']),
                  esc('{:,}'.format(int(m['rich_model']['context'])).replace(',', '.')) if str(m['rich_model'].get('context') or '').isdigit() else esc(m['rich_model'].get('context') or '–'))
               for m in rich_models)
table_pg = ('<h2>Vergleich: Preis &amp; Kontext</h2>'
 '<p class="mut">Alle Modelle mit dokumentiertem API-Preis. Anbieterangaben in US-Dollar pro 1 Million Token; '
 'Stand wie im jeweiligen Steckbrief. Sortiert nach Anbieter und Modell.</p>'
 '<table><thead><tr><th>Modell</th><th>Eingabe / 1M</th><th>Ausgabe / 1M</th><th>Kontext (Token)</th></tr></thead>'
 '<tbody>%s</tbody></table>' % rows)

# Model pages: 2 per page
pages = [intro, table_pg]
cards = [model_card(m) for m in models]
for i in range(0, len(cards), 2):
    pages.append(''.join(cards[i:i+2]))

extra = '''
.mcard{border:1px solid #d9dfe9;border-radius:8px;padding:4mm;margin-bottom:4mm;break-inside:avoid}
.mhead{display:flex;align-items:center;gap:10px;margin-bottom:2mm}
.mlogo{max-width:34mm;max-height:11mm;object-fit:contain}
.minit{display:inline-flex;align-items:center;justify-content:center;width:11mm;height:11mm;background:#eef5fc;color:#1d6bc0;border:1px solid #cfe0f3;border-radius:8px;font-weight:800;font-size:11pt}
.mname{font-size:13pt;font-weight:800;color:#093a6a;line-height:1.2}
.mcomp{font-size:8.5pt;color:#6b7080}
.msum{font-weight:600;margin-bottom:1mm}
.mdet{font-size:8.8pt;color:#3a3e4c;margin-bottom:2mm}
.facts{display:grid;grid-template-columns:1fr 1fr;gap:1mm 4mm;margin:1.5mm 0}
.fact{border-top:1px solid #eceef4;padding:1mm 0;break-inside:avoid}
.fact span{display:block;font-size:7.4pt;color:#6b7080}
.fact b{font-size:8.6pt}
.row{display:flex;gap:3mm;border-top:1px solid #eceef4;padding:1mm 0;font-size:8.4pt}
.row span{flex:0 0 18mm;font-weight:700;color:#093a6a}
.row p{margin:0;color:#3a3e4c}
.mcard .src{margin-top:2mm}
'''

logo = logo_inline(os.path.join(ROOT, 'content', 'branding', 'logo.svg'))
html_doc = render('Intelligenz Welt', 'PDF-Sammelband · Modell-Radar', reviewed,
                  'Alle Modell-Portraits %d' % 2026,
                  '%d Modell-Steckbriefe mit Stärken, Kosten und Einsatzzwecken. Mit Vergleichstabellen, '
                  'Quellen und Abrufdaten.' % len(models),
                  pages, impressum_page(), extra, logo_svg=logo)
hp = os.path.join(OUT, 'iw-alle-modell-portraits-2026-testversion.html')
pp = os.path.join(OUT, 'iw-alle-modell-portraits-2026-testversion.pdf')
open(hp, 'w').write(html_doc)
to_pdf(hp, pp)
print('OK', pp, os.path.getsize(pp))
