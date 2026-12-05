"""KI-Bilder erstellen: Einsteiger-Guide (IW guide product 4)."""
import sys, os, datetime, base64
sys.path.insert(0, os.path.dirname(__file__))
from common_pdf import esc, render, to_pdf, logo_inline, impressum_page
from kibilder_data import PAGES
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'site', 'src', 'guides', 'files')
os.makedirs(OUT, exist_ok=True)
TODAY = datetime.date.today().isoformat()

def block(b):
    k, c = b
    if k == 'h3': return '<h3>%s</h3>' % c
    if k == 'p': return '<p>%s</p>' % c
    if k == 'ul': return '<ul>%s</ul>' % ''.join('<li>%s</li>' % x for x in c)
    if k == 'steps': return '<ol class="steps">%s</ol>' % ''.join('<li>%s</li>' % x for x in c)
    if k == 'merk': return '<div class="merk">%s</div>' % c
    if k == 'warn': return '<div class="warn">%s</div>' % c
    if k == 'table':
        rows = [r.split('|') for r in c.strip().split('\n')]
        return '<table><thead><tr>%s</tr></thead><tbody>%s</tbody></table>' % (
            ''.join('<th>%s</th>' % x for x in rows[0]),
            ''.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % x for x in r) for r in rows[1:]))
    raise ValueError(k)

toc = []
pages = []
for kick, title, lead, blocks in PAGES:
    toc.append('<li>%s <span class="mut">· %s</span></li>' % (esc(title), esc(kick)))
    h = '<div class="kick">%s</div><h2>%s</h2>' % (esc(kick), esc(title))
    if lead: h += '<p class="lead">%s</p>' % esc(lead)
    pages.append(h + ''.join(block(b) for b in blocks))
tocpage = '<h2>Inhalt</h2><ol class="toc">%s</ol>' % ''.join(toc)
pages.insert(0, tocpage)

# Cover: KI-generiertes Bild (abgedunkelt, mit eingebranntem "KI-generiert"-Label) statt Verlaufsfarbe.
cover_img = base64.b64encode(open(os.path.join(OUT, 'iw-ki-bilder-cover.jpg'), 'rb').read()).decode()
extra = ('.kick{font-size:8pt;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#1d6bc0;margin-top:2mm}'
 '.lead{font-size:11pt;color:#4a4e5c}'
 'ol.steps{counter-reset:s;list-style:none;padding:0}ol.steps li{counter-increment:s;padding-left:9mm;position:relative;margin-bottom:2.5mm}'
 'ol.steps li:before{content:counter(s);position:absolute;left:0;top:0;width:6mm;height:6mm;background:#1d6bc0;color:#fff;border-radius:50%;text-align:center;font-weight:700;font-size:8.5pt;line-height:6mm}'
 'ol.toc{columns:2;font-size:9.5pt}'
 + ".cover{background:linear-gradient(rgba(6,30,56,.55),rgba(6,30,56,.72)),url('data:image/jpeg;base64," + cover_img + "') center/cover no-repeat}")
logo = logo_inline(os.path.join(ROOT, 'content', 'branding', 'logo.svg'))
doc = render('Intelligenz Welt', 'PDF-Guide', TODAY, 'KI-Bilder erstellen',
             'Einsteiger-Guide mit Prompts, Stilen und Rechtshinweisen: vom ersten Bild bis zum sauberen Veröffentlichen.',
             pages, impressum_page(), extra, logo_svg=logo)
hp = os.path.join(OUT, 'iw-ki-bilder-erstellen-testversion.html')
pp = os.path.join(OUT, 'iw-ki-bilder-erstellen-testversion.pdf')
open(hp, 'w').write(doc); to_pdf(hp, pp); print('OK', os.path.getsize(pp))
