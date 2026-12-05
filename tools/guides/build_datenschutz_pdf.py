"""Datenschutz-Checkliste für KI-Tools (privat und im Beruf) – IW guide product (Testversion).
Cover mit abgedunkeltem KI-Bild als Hintergrund (Backdrop-Test)."""
import sys, os, datetime
sys.path.insert(0, os.path.dirname(__file__))
from common_pdf import esc, render, to_pdf, logo_inline, impressum_page, img_b64
from datenschutz_data import PAGES, SOURCES
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'site', 'src', 'guides', 'files')
os.makedirs(OUT, exist_ok=True)
TODAY = datetime.date.today().isoformat()
SLUG = 'iw-datenschutz-checkliste-ki-tools-testversion'

def block(b):
    k, c = b
    if k == 'h3': return '<h3>%s</h3>' % c
    if k == 'p': return '<p>%s</p>' % c
    if k == 'ul': return '<ul>%s</ul>' % ''.join('<li>%s</li>' % x for x in c)
    if k == 'check': return '<ul class="chk">%s</ul>' % ''.join('<li>%s</li>' % x for x in c)
    if k == 'steps': return '<ol class="steps">%s</ol>' % ''.join('<li>%s</li>' % x for x in c)
    if k == 'merk': return '<div class="merk">%s</div>' % c
    if k == 'warn': return '<div class="warn">%s</div>' % c
    if k == 'note': return '<div class="note">%s</div>' % c
    if k == 'table':
        rows = [r.split('|') for r in c]
        return '<table><thead><tr>%s</tr></thead><tbody>%s</tbody></table>' % (
            ''.join('<th>%s</th>' % x for x in rows[0]),
            ''.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % x for x in r) for r in rows[1:]))
    raise ValueError(k)

toc, pages = [], []
for i, (kick, title, lead, blocks) in enumerate(PAGES):
    toc.append('<li>%s <span class="mut">· %s</span></li>' % (esc(title), esc(kick)))
    h = '<div class="kick">%s</div><h2>%s</h2>' % (esc(kick), esc(title))
    if lead: h += '<p class="lead">%s</p>' % esc(lead)
    pages.append(h + ''.join(block(b) for b in blocks))
pages.insert(0, '<h2>Inhalt</h2><ol class="toc">%s</ol>' % ''.join(toc))

src = '<h2>Quellen</h2><p class="mut">Abgerufen im Dezember 2026. Die Nummern in eckigen Klammern im Text verweisen auf diese Liste.</p><div class="src"><ol>%s</ol></div>' % ''.join(
    '<li>%s<br><a href="%s">%s</a></li>' % (esc(t), esc(u), esc(u)) for t, u in SOURCES)
pages.append(src)
last = impressum_page()

bg = img_b64(os.path.join(os.path.dirname(__file__), 'assets', 'iw-guide-datenschutz-cover.jpg')).replace('image/png', 'image/jpeg')
extra = ('.kick{font-size:8pt;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#1d6bc0;margin-top:2mm}'
 '.lead{font-size:11pt;color:#4a4e5c}'
 'ol.steps{counter-reset:s;list-style:none;padding:0}ol.steps li{counter-increment:s;padding-left:9mm;position:relative;margin-bottom:2.5mm}'
 'ol.steps li:before{content:counter(s);position:absolute;left:0;top:0;width:6mm;height:6mm;background:#1d6bc0;color:#fff;border-radius:50%;text-align:center;font-weight:700;font-size:8.5pt;line-height:6mm}'
 'ol.toc{columns:2;font-size:9.5pt}'
 'ul.chk{list-style:none;padding-left:0}ul.chk li{position:relative;padding-left:7mm;margin-bottom:2mm}ul.chk li:before{content:"\\2610";position:absolute;left:0;top:-.3mm;font-size:12pt;color:#093a6a}'
 '@page{@bottom-left{content:"Intelligenz Welt · Datenschutz-Checkliste"}}@page:first{@bottom-left{content:"Intelligenz Welt · Datenschutz-Checkliste"}}'
 '.cover{background:linear-gradient(rgba(5,16,40,.58),rgba(5,16,40,.80)),url(@@BG@@) center/cover no-repeat;min-height:118mm}').replace('@@BG@@', bg)
logo = logo_inline(os.path.join(ROOT, 'content', 'branding', 'logo.svg'))
doc = render('Intelligenz Welt', 'PDF-Checkliste', TODAY, 'Datenschutz-Checkliste für KI-Tools',
             'Privat und im Beruf: Was du eingeben darfst, welche Einstellungen zählen und was du vor dem ersten Prompt klären solltest. Mit Ampel, Vorlagen und Ein-Seiten-Checkliste.',
             pages, last, extra, logo_svg=logo)
hp = os.path.join(OUT, SLUG + '.html'); pp = os.path.join(OUT, SLUG + '.pdf')
open(hp, 'w', encoding='utf-8').write(doc); to_pdf(hp, pp); print('OK', os.path.getsize(pp))
