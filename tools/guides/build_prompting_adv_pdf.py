"""Prompting für Fortgeschrittene: Muster, Fehler, Prüfroutinen (IW guide product, Testversion)."""
import sys, os, datetime
sys.path.insert(0, os.path.dirname(__file__))
from common_pdf import esc, render, to_pdf, logo_inline, impressum_page
from prompting_adv_data import PAGES
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'site', 'src', 'guides', 'files')
os.makedirs(OUT, exist_ok=True)
TODAY = datetime.date.today().isoformat()

def block(b):
    k, c = b
    if k == 'h3': return '<h3>%s</h3>' % c
    if k == 'p': return '<p>%s</p>' % c
    if k == 'pre': return '<div class="pbox">%s</div>' % esc(c)
    if k == 'ul': return '<ul>%s</ul>' % ''.join('<li>%s</li>' % x for x in c)
    if k == 'steps': return '<ol class="steps">%s</ol>' % ''.join('<li>%s</li>' % x for x in c)
    if k == 'merk': return '<div class="merk">%s</div>' % c
    if k == 'warn': return '<div class="warn">%s</div>' % c
    if k == 'note': return '<div class="note">%s</div>' % c
    if k == 'table':
        rows = [r.split('|') for r in c]
        return '<table><thead><tr>%s</tr></thead><tbody>%s</tbody></table>' % (
            ''.join('<th>%s</th>' % x for x in rows[0]),
            ''.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % x for x in r) for r in rows[1:]))
    if k == 'dl': return '<table><tbody>%s</tbody></table>' % ''.join('<tr><td><b>%s</b></td><td>%s</td></tr>' % (esc(a), esc(b2)) for a, b2 in c)
    raise ValueError(k)

toc, pages = [], []
for kick, title, lead, blocks in PAGES:
    toc.append('<li>%s <span class="mut">· %s</span></li>' % (esc(title), esc(kick)))
    h = '<div class="kick">%s</div><h2>%s</h2>' % (esc(kick), esc(title))
    if lead: h += '<p class="lead">%s</p>' % esc(lead)
    pages.append(h + ''.join(block(b) for b in blocks))
pages.insert(0, '<h2>Inhalt</h2><ol class="toc">%s</ol>' % ''.join(toc))
extra = ('.kick{font-size:8pt;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#1d6bc0;margin-top:2mm}.lead{font-size:11pt;color:#4a4e5c}'
 'ol.steps{counter-reset:s;list-style:none;padding:0}ol.steps li{counter-increment:s;padding-left:9mm;position:relative;margin-bottom:2.5mm}'
 'ol.steps li:before{content:counter(s);position:absolute;left:0;top:0;width:6mm;height:6mm;background:#1d6bc0;color:#fff;border-radius:50%;text-align:center;font-weight:700;font-size:8.5pt;line-height:6mm}'
 'ol.toc{font-size:9.5pt}'
 '.pbox{background:#f1f5f9;border:1px solid #e2e8f0;border-radius:5px;padding:2.5mm 3mm;font-size:8.8pt;font-family:"Liberation Mono",monospace;white-space:pre-wrap;margin:2mm 0 3mm;break-inside:avoid}')
logo = logo_inline(os.path.join(ROOT, 'content', 'branding', 'logo.svg'))
doc = render('Intelligenz Welt', 'PDF-Guide', TODAY, 'Prompting für Fortgeschrittene',
             'Muster, Fehler, Prüfroutinen: wie du Aufträge an KI klar formulierst und Antworten kontrollierst, bevor du sie benutzt.',
             pages, impressum_page(), extra, logo_svg=logo)
hp = os.path.join(OUT, 'iw-prompting-fortgeschrittene-testversion.html')
pp = os.path.join(OUT, 'iw-prompting-fortgeschrittene-testversion.pdf')
open(hp, 'w').write(doc); to_pdf(hp, pp); print('OK', os.path.getsize(pp))
