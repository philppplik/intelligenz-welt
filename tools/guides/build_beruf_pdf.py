# -*- coding: utf-8 -*-
"""KI im Beruf: 12 praktische Arbeitsablaeufe mit Beispielen (IW guide product)."""
import sys, os, datetime, base64
sys.path.insert(0, os.path.dirname(__file__))
from common_pdf import esc, render, to_pdf, logo_inline, img_b64, impressum_page
from beruf_data import INTRO_PAGE, OVERVIEW_PAGE, WORKFLOWS, SOURCES_PAGE

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'site', 'src', 'guides', 'files')
os.makedirs(OUT, exist_ok=True)
TODAY = datetime.date.today().isoformat()

EXTRA_CSS = '''
.wf-kick{font-size:8pt;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#1d6bc0;margin:0 0 1mm}
.wf-head{display:flex;align-items:baseline;gap:3mm;border-bottom:2px solid #1d6bc0;padding-bottom:1.5mm;margin:0 0 3mm}
.wf-num{font-size:20pt;font-weight:800;color:#cfe0f3;line-height:1}
.wf-head h2{border:0;padding:0;margin:0;flex:1}
.ex-prompt{background:#f1f5f9;border:1px solid #e2e8f0;border-radius:6px;padding:3.5mm 4.5mm;margin:2mm 0;break-inside:avoid}
.ex-prompt .lbl,.ex-out .lbl{font-size:7.5pt;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:#64748b;display:block;margin-bottom:1.5mm}
.ex-prompt p{font-family:Consolas,Menlo,monospace;font-size:8.8pt;margin:0}
.ex-out{background:#eff6ff;border:1px solid #cfe0f3;border-radius:6px;padding:3.5mm 4.5mm;margin:2mm 0 3mm;break-inside:avoid}
.ex-out p{font-size:9pt;margin:0}
.toolrow{font-size:8pt;color:#6b7080;border-top:1px solid #eceef4;margin-top:4mm;padding-top:2mm}
.toolrow a{color:#1d6bc0}
.cover{position:relative}
.cover::after{content:"Titelbild: KI-generiert";position:absolute;right:15mm;bottom:4mm;font-size:7pt;opacity:.75}
'''

def block(b):
    k = b[0]
    if k == 'h3': return '<h3>%s</h3>' % b[1]
    if k == 'p': return '<p>%s</p>' % b[1]
    if k == 'ul': return '<ul>%s</ul>' % ''.join('<li>%s</li>' % x for x in b[1])
    if k == 'steps': return '<ol>%s</ol>' % ''.join('<li>%s</li>' % x for x in b[1])
    if k == 'merk': return '<div class="merk">%s</div>' % b[1]
    if k == 'warn': return '<div class="warn">%s</div>' % b[1]
    if k == 'note': return '<div class="note">%s</div>' % b[1]
    if k == 'ex':
        prompt, out = b[1]
        return ('<div class="ex-prompt"><span class="lbl">Beispiel-Prompt zum Kopieren</span><p>%s</p></div>'
                '<div class="ex-out"><span class="lbl">So sieht ein typisches Ergebnis aus (Muster)</span><p>%s</p></div>'
                % (prompt, out))
    if k == 'tools':
        links = ' &middot; '.join('<a href="%s">%s</a>' % (esc(u), esc(n)) for n, u in b[1])
        return '<div class="toolrow"><b>Genannte Werkzeuge:</b> %s</div>' % links
    raise ValueError(k)

pages = [INTRO_PAGE, OVERVIEW_PAGE]
for num, kicker, title, blocks in WORKFLOWS:
    h = ('<div class="wf-head"><span class="wf-num">%02d</span><h2>%s</h2></div>'
         '<div class="wf-kick">Arbeitsablauf %d von 12 · %s</div>' % (num, esc(title), num, esc(kicker)))
    h += ''.join(block(b) for b in blocks)
    pages.append(h)
pages.append(SOURCES_PAGE)

logo = logo_inline(os.path.join(ROOT, 'content', 'branding', 'logo.svg'))

# Optional darkened AI cover backdrop instead of plain gradient.
img_path = os.environ.get('COVER_IMG', '')
extra = EXTRA_CSS
if img_path and os.path.exists(img_path):
    b64 = base64.b64encode(open(img_path, 'rb').read()).decode()
    extra += ('.cover{background:linear-gradient(135deg,rgba(7,42,78,.90),rgba(23,86,150,.78)),'
              'url(data:image/png;base64,%s) center/cover no-repeat}' % b64)

html_doc = render('Intelligenz Welt', 'Praxis-Guide', TODAY,
                  'KI im Beruf: 12 praktische Arbeitsabläufe mit Beispielen',
                  'Zwölf Schritt-für-Schritt-Workflows für den Büroalltag: E-Mails, Protokolle, '
                  'Präsentationen, Tabellen, Recherche und mehr. Jeder Ablauf mit fertigem '
                  'Beispiel-Prompt zum Kopieren.',
                  pages, impressum_page(), extra_css=extra, logo_svg=logo)

hp = os.path.join(OUT, 'iw-ki-im-beruf-testversion.html')
pp = os.path.join(OUT, 'iw-ki-im-beruf-testversion.pdf')
open(hp, 'w', encoding='utf-8').write(html_doc)
to_pdf(hp, pp)
print('OK', pp, os.path.getsize(pp))
