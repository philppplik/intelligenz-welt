"""KI für Hobbyisten: der Einstieg (IW guide product 2)."""
import sys, os, datetime
sys.path.insert(0, os.path.dirname(__file__))
from common_pdf import esc, render, to_pdf, logo_inline, impressum_page
from guide_data import PAGES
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
        rows = [r.split('|') for r in c]
        return '<table><thead><tr>%s</tr></thead><tbody>%s</tbody></table>' % (
            ''.join('<th>%s</th>' % x for x in rows[0]),
            ''.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % x for x in r) for r in rows[1:]))
    if k == 'dl': return '<table><tbody>%s</tbody></table>' % ''.join('<tr><td><b>%s</b></td><td>%s</td></tr>' % (esc(a), esc(b2)) for a, b2 in c)
    raise ValueError(k)

toc = []
pages = []
for i, (kick, title, lead, blocks) in enumerate(PAGES):
    toc.append('<li>%s <span class="mut">· %s</span></li>' % (esc(title), esc(kick)))
    h = '<div class="kick">%s</div><h2>%s</h2>' % (esc(kick), esc(title))
    if lead: h += '<p class="lead">%s</p>' % esc(lead)
    pages.append(h + ''.join(block(b) for b in blocks))
tocpage = '<h2>Inhalt</h2><ol class="toc">%s</ol>' % ''.join(toc)
pages.insert(0, tocpage)
extra = '.kick{font-size:8pt;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#1d6bc0;margin-top:2mm}.lead{font-size:11pt;color:#4a4e5c}ol.steps{counter-reset:s;list-style:none;padding:0}ol.steps li{counter-increment:s;padding-left:9mm;position:relative;margin-bottom:2.5mm}ol.steps li:before{content:counter(s);position:absolute;left:0;top:0;width:6mm;height:6mm;background:#1d6bc0;color:#fff;border-radius:50%;text-align:center;font-weight:700;font-size:8.5pt;line-height:6mm}ol.toc{columns:2;font-size:9.5pt}'
logo = logo_inline(os.path.join(ROOT, 'content', 'branding', 'logo.svg'))
doc = render('Intelligenz Welt', 'PDF-Guide', TODAY, 'KI für Hobbyisten: der Einstieg',
             'Vom ersten Chatbot bis zum eigenen kleinen Projekt: kostenlose Werkzeuge, gute Prompts, Datenschutz und typische Fallstricke.',
             pages, impressum_page(), extra, logo_svg=logo)
hp = os.path.join(OUT, 'iw-ki-fuer-hobbyisten-testversion.html')
pp = os.path.join(OUT, 'iw-ki-fuer-hobbyisten-testversion.pdf')
open(hp, 'w').write(doc); to_pdf(hp, pp); print('OK', os.path.getsize(pp))
