"""KI-Glossar für den Alltag: 100 Begriffe (IW guide product 4). Cover: abgedunkeltes KI-Bild."""
import sys, os, datetime, base64, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from common_pdf import esc, render, to_pdf, logo_inline, impressum_page
from glossar_data import CHAPTERS, SOURCES
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'site', 'src', 'guides', 'files')
ASSET = os.path.join(ROOT, 'content', 'guides', 'glossar-cover.jpg')
os.makedirs(OUT, exist_ok=True)
TODAY = datetime.date.today().isoformat()
img = 'data:image/jpeg;base64,' + base64.b64encode(open(ASSET, 'rb').read()).decode()

pages = []
terms = []
intro = ('<div class="kick">Start</div><h2>So nutzt du dieses Glossar</h2>'
 '<p class="lead">100 Begriffe aus der Welt der KI, in einfachem Deutsch erklärt, mit je einem Beispiel aus dem Alltag.</p>'
 '<p>Du musst das Glossar nicht von vorn nach hinten lesen. Schlag nach, was dir begegnet, oder arbeite ein Kapitel pro Abend durch. '
 'Die zehn Kapitel gehen von den Grundlagen über Chatbots und Prompting bis zu Recht, Datenschutz und gesundem Umgang.</p>'
 '<div class="merk"><b>Wichtig:</b> Dieses Glossar erklärt Begriffe. Es ersetzt keine Rechts-, Steuer- oder Anlageberatung. '
 'Bei Recht und Datenschutz zählt der Gesetzestext und die Auskunft einer fachkundigen Stelle.</div>'
 '<h3>Aufbau</h3><ol class="toc">%s</ol>'
 '<h3>Hinweise zu Aktualität</h3><p>Stand: Dezember 2026. KI-Produkte, Preise und Gesetzesfristen ändern sich schnell. '
 'Wo es auf Details ankommt, steht der Hinweis, bei Anbieter oder Quelle nachzusehen. Quellen findest du am Ende.</p>'
 % ''.join('<li><b>%s</b> %s <span class="mut">· %s</span></li>' % (esc(c[0]), esc(c[1]), '%d Begriffe' % len(c[3])) for c in CHAPTERS))
pages.append(intro)
n = 0
for kick, title, lead, items in CHAPTERS:
    h = '<div class="kick">%s</div><h2>%s</h2><p class="lead">%s</p>' % (esc(kick), esc(title), esc(lead))
    for t, d, ex in items:
        n += 1
        terms.append((t, n, kick))
        h += ('<div class="term"><div class="tn"><span class="num">%d</span> %s</div><p>%s</p><p class="ex"><b>Im Alltag:</b> %s</p></div>'
              % (n, esc(t), esc(d), esc(ex)))
    pages.append(h)
assert n == 100
idx = '<div class="kick">Nachschlagen</div><h2>Alphabetisches Register</h2><div class="idx">%s</div>' % ''.join(
    '<div><span>%s</span><span class="mut">Nr. %d · %s</span></div>' % (esc(t), k, esc(c)) for t, k, c in sorted(terms, key=lambda x: x[0].lower().replace('ä','a').replace('ö','o').replace('ü','u')))
pages.append(idx)
src = ('<div class="kick">Belege</div><h2>Quellen und weiterführende Links</h2>'
 '<p>Diese Seiten wurden beim Erstellen geprüft und decken die genannten Grundlagen ab. Aussagen zu Gesetzen sind vereinfacht; maßgeblich ist der Originaltext.</p>'
 '<div class="src"><ol>%s</ol></div>'
 '<h3>Zum Bild auf dem Cover</h3><p>Das Titelbild ist KI-generiert und rein illustrativ. Es zeigt keine realen Personen oder Orte.</p>'
 % ''.join('<li>%s<br><a href="%s">%s</a></li>' % (esc(a), esc(u), esc(u)) for a, u in SOURCES))
pages.append(src)

extra = '''
.cover{min-height:112mm;position:relative;background:linear-gradient(rgba(4,9,24,.50),rgba(4,9,24,.72)),url(%s) center/cover no-repeat !important;border-bottom:0}
.cover .kicker{margin-top:24mm}
.cover h1{font-size:32pt}
.kigen{position:absolute;right:15mm;bottom:6mm;font-size:7.5pt;letter-spacing:.06em;background:rgba(0,0,0,.55);color:#fff;border:1px solid rgba(255,255,255,.5);border-radius:4px;padding:1mm 2.5mm}
.kick{font-size:8pt;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#1d6bc0;margin-top:2mm}
.lead{font-size:11pt;color:#4a4e5c}
.term{break-inside:avoid;margin:0 0 3.2mm;padding:0 0 2.2mm;border-bottom:1px solid #eceef4}
.term p{margin:0 0 1mm}
.tn{font-size:11.2pt;font-weight:800;color:#093a6a;margin-bottom:.8mm}
.num{display:inline-block;min-width:7mm;text-align:center;background:#1d6bc0;color:#fff;border-radius:3mm;font-size:8pt;padding:.3mm 1.5mm;margin-right:1.5mm;vertical-align:1px}
.ex{font-size:9pt;color:#4a4e5c}
ol.toc{font-size:9pt;line-height:1.35}ol.toc li{margin-bottom:.4mm}
.idx{columns:2;column-gap:8mm;font-size:8.6pt}
.idx div{break-inside:avoid;display:flex;justify-content:space-between;gap:3mm;border-bottom:1px solid #eceef4;padding:.7mm 0}
''' % img
logo = logo_inline(os.path.join(ROOT, 'content', 'branding', 'logo.svg'))
doc = render('Intelligenz Welt', 'PDF-Glossar', TODAY, 'KI-Glossar für den Alltag',
             '100 Begriffe verständlich erklärt: von Prompt und Token bis Datenschutz und KI-Verordnung.',
             pages, impressum_page(), extra, logo_svg=logo)
doc = doc.replace('<div class="testbadge">', '<span class="kigen">KI-generiertes Bild</span><div class="testbadge">', 1)
hp = os.path.join(OUT, 'iw-ki-glossar-alltag-testversion.html')
pp = os.path.join(OUT, 'iw-ki-glossar-alltag-testversion.pdf')
open(hp, 'w').write(doc); to_pdf(hp, pp); print('OK', os.path.getsize(pp))
