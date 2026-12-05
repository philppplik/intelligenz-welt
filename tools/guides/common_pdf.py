"""Shared A4 print layout for the IW guide PDFs (stdlib only, Chrome prints to PDF).
Every page carries a TESTVERSION marker in the @page footer; the cover adds a badge."""
import html, os, re, shutil, subprocess, base64

esc = lambda s: html.escape(str(s), quote=True)

CSS = '''
@page{size:A4;margin:17mm 15mm 20mm 15mm;
 @bottom-left{content:"%(brand)s · %(kind)s · Stand %(date)s";font:7.5pt Helvetica,Arial,sans-serif;color:#8a8f9c}
 @bottom-center{content:"TESTVERSION – interner Test, kein Verkauf";font:700 7.5pt Helvetica,Arial,sans-serif;color:#b91c1c;letter-spacing:.06em}
 @bottom-right{content:"Seite " counter(page) " von " counter(pages);font:7.5pt Helvetica,Arial,sans-serif;color:#8a8f9c}}
@page:first{margin-top:0;margin-left:0;margin-right:0;
 @bottom-left{content:"%(brand)s · %(kind)s · Stand %(date)s";font:7.5pt Helvetica,Arial,sans-serif;color:#8a8f9c;margin-left:15mm}
 @bottom-center{content:"TESTVERSION – interner Test, kein Verkauf";font:700 7.5pt Helvetica,Arial,sans-serif;color:#b91c1c;letter-spacing:.06em}
 @bottom-right{content:"Seite " counter(page) " von " counter(pages);font:7.5pt Helvetica,Arial,sans-serif;color:#8a8f9c;margin-right:15mm}}
*{box-sizing:border-box}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{margin:0;font:9.8pt/1.55 Helvetica,Arial,"Liberation Sans",sans-serif;color:#1a1c24;background:#fff}
a{color:%(ac)s;text-decoration:underline;text-decoration-color:rgba(0,0,0,.25)}
.pg{break-after:page}.pg:last-of-type{break-after:auto}
.cover{padding:14mm 15mm 10mm;margin-bottom:7mm;background:linear-gradient(135deg,%(dk)s,%(ac)s);color:#fff;border-bottom:1px solid %(line)s}
.cover .brand{display:flex;align-items:center;gap:10px;font-weight:800;font-size:14pt;letter-spacing:-.01em}
.cover .brand svg,.cover .brand img{height:30px;width:30px;background:#fff;border-radius:8px;padding:2px}
.cover .kicker{margin-top:12mm;font-size:9pt;font-weight:700;letter-spacing:.14em;text-transform:uppercase;opacity:.85}
.cover h1{margin:3mm 0 3mm;font-size:30pt;line-height:1.08;letter-spacing:-.02em}
.cover p{margin:0;font-size:11pt;opacity:.92;max-width:150mm}
.testbadge{display:inline-block;margin-top:7mm;background:#fff;color:#b91c1c;border:2px solid #b91c1c;border-radius:6px;padding:2.5mm 5mm;font-weight:800;font-size:10pt;letter-spacing:.05em}
h2{font-size:14pt;margin:5mm 0 2.5mm;padding-bottom:1.5mm;border-bottom:2px solid %(ac)s;color:%(dk)s;break-after:avoid}
h3{font-size:11pt;margin:4mm 0 1.5mm;color:%(dk)s;break-after:avoid}
p{margin:0 0 2.5mm}
ul,ol{margin:1mm 0 3mm;padding-left:5.5mm}
li{margin-bottom:1.2mm}
.mut{color:#6b7080}
.merk{background:%(soft)s;border:1px solid %(line)s;border-radius:6px;padding:3.5mm 4.5mm;margin:4mm 0;break-inside:avoid}
.merk b{color:%(dk)s}
.note{border:1px dashed %(ac)s;background:#eff6ff;border-radius:6px;padding:3mm 4mm;font-size:9pt;margin:3mm 0;break-inside:avoid}
.warn{border:1px solid #f59e0b;background:#fffbeb;border-radius:6px;padding:3mm 4mm;font-size:9pt;margin:3mm 0;break-inside:avoid}
table{width:100%%;border-collapse:collapse;font-size:8.6pt}
tr{break-inside:avoid}
th{font-size:7.8pt;color:#6b7080;font-weight:600;text-transform:uppercase;letter-spacing:.04em;padding:4px 6px;text-align:left;border-bottom:1px solid #cfd3de}
td{padding:3px 6px;text-align:left;border-bottom:1px solid #eceef4;vertical-align:top}
tbody tr:nth-child(even) td{background:#f8f9fc}
.src{font-size:7.8pt;color:#6b7080;overflow-wrap:anywhere}
.src ol{columns:2;column-gap:6mm;margin:1mm 0 0;padding-left:5mm}
.src li{break-inside:avoid;margin-bottom:.8mm}
.foot-note{margin-top:5mm;font-size:8pt;color:#6b7080}
.print-btn{position:fixed;right:12px;top:12px;background:%(ac)s;color:#fff;border:0;border-radius:8px;padding:10px 16px;font:600 14px Arial,sans-serif;cursor:pointer}
@media print{.print-btn{display:none}}
'''

def render(brand, kind, date_label, title, subtitle, pages, last_html, extra_css='', ac='#1d6bc0', dk='#093a6a', soft='#eef5fc', line='#cfe0f3', logo_svg=''):
    css = (CSS % {'brand': brand, 'kind': kind, 'date': date_label, 'ac': ac, 'dk': dk, 'soft': soft, 'line': line}) + extra_css
    cover = ('<div class="cover"><div class="brand">%s<span>%s</span></div>'
             '<div class="kicker">%s</div><h1>%s</h1><p>%s</p>'
             '<div class="testbadge">TESTVERSION · interner Testlauf · nicht zum Verkauf bestimmt</div></div>'
             % (logo_svg, esc(brand), esc(kind), esc(title), esc(subtitle)))
    body = ''
    for i, p in enumerate(pages):
        body += '<div class="pg">%s%s</div>' % (cover if i == 0 else '', p)
    body += '<div class="pg">%s</div>' % last_html
    return ('<!doctype html><html lang="de"><head><meta charset="utf-8">'
            '<meta name="robots" content="noindex,nofollow">'
            '<title>%s</title><style>%s</style></head><body>'
            '<button class="print-btn" onclick="window.print()">Als PDF speichern / drucken</button>%s</body></html>'
            % (esc(title + ' – TESTVERSION'), css, body))

def to_pdf(html_path, pdf_path):
    chrome = shutil.which('google-chrome') or shutil.which('chromium') or shutil.which('chromium-browser')
    if not chrome: raise SystemExit('no chrome found')
    tmp = pdf_path + '.tmp'
    if os.path.exists(tmp): os.remove(tmp)
    r = subprocess.run([chrome, '--headless', '--no-sandbox', '--disable-gpu',
                        '--no-pdf-header-footer', '--print-to-pdf=' + os.path.abspath(tmp),
                        'file://' + os.path.abspath(html_path)], capture_output=True)
    if not (os.path.exists(tmp) and os.path.getsize(tmp) > 1000 and open(tmp,'rb').read(5) == b'%PDF-'):
        raise SystemExit('pdf render failed: ' + r.stderr.decode()[:300])
    os.replace(tmp, pdf_path)

def logo_inline(path, viewbox='0 0 637 641'):
    s = open(path, encoding='utf-8').read()
    s = re.sub(r'<svg[^>]*>', '<svg xmlns="http://www.w3.org/2000/svg" viewBox="%s" width="30" height="30">' % viewbox, s, count=1)
    return s

def img_b64(path):
    ext = os.path.splitext(path)[1].lower()
    mime = 'image/svg+xml' if ext == '.svg' else 'image/png'
    return 'data:%s;base64,%s' % (mime, base64.b64encode(open(path,'rb').read()).decode())

def impressum_page(brand_note=''):
    return ('<h2>Impressum &amp; Redaktionsschluss</h2>'
      '<h3>Angaben gemäß § 5 TMG</h3>'
      '<p>Philipp Paulik<br>Mozartstraße 1<br>53819 Neunkirchen-Seelscheid<br>Nordrhein-Westfalen</p>'
      '<p>E-Mail: <a href="mailto:philipp.l.paulik@gmail.com">philipp.l.paulik@gmail.com</a></p>'
      '<h3>Redaktion &amp; KI-Kennzeichnung</h3>'
      '<p>Redaktion: Philipp Paulik, Intelligenz Welt. Diese Sammlung wurde mit KI-Unterstützung '
      'erstellt und redaktionell geprüft. Angaben zu Modellen, Preisen und Zugängen stammen aus den '
      'jeweils verlinkten Quellen und können sich ändern; maßgeblich ist die Anbieterseite.</p>'
      + brand_note +
      '<h3>Status dieses Dokuments</h3>'
      '<p><b>Testversion.</b> Dieses PDF ist ein interner Testlauf der geplanten Download-Produkte '
      'von intelligenz-welt.de. Es ist nicht zum Verkauf bestimmt; ein Kauf ist derzeit nicht möglich '
      'und es werden keine Zahlungen angenommen.</p>'
      '<p class="foot-note">Es gilt das Impressum und die Datenschutzerklärung von '
      '<a href="https://intelligenz-welt.de/impressum/">intelligenz-welt.de</a>.</p>')
