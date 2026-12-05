"""Prompt-Bibliothek Alltag (IW guide product 3): PDF + plain text file."""
import sys, os, datetime
sys.path.insert(0, os.path.dirname(__file__))
from common_pdf import esc, render, to_pdf, logo_inline, impressum_page
from prompts_data import CATS

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'site', 'src', 'guides', 'files')
os.makedirs(OUT, exist_ok=True)
TODAY = datetime.date.today().isoformat()

total = sum(len(p) for _, p in CATS)

intro = ('<h2>So nutzt du diese Bibliothek</h2>'
 '<p>Diese Sammlung enthält %d Prompts für Alltag, Lernen und Hobby: kopieren, Platzhalter füllen, '
 'fertig. Jeder Prompt steht in einem grauen Kasten – alles in [eckigen Klammern] ersetzt du durch '
 'deine Angaben. Darunter steht in einem Satz, warum der Prompt wirkt.</p>'
 '<div class="merk"><b>Merksatz:</b> Ein Prompt ist ein Rezept, keine Bestellung. Je genauer deine '
 'Zutaten (Kontext, Ziel, Grenzen), desto besser das Ergebnis.</div>'
 '<h3>Drei Regeln für bessere Antworten</h3>'
 '<ul><li><b>Kontext geben:</b> Wer du bist, wofür es ist, was du schon weißt.</li>'
 '<li><b>Format vorgeben:</b> Tabelle, Liste, Länge, Ton – sonst wählt das Modell für dich.</li>'
 '<li><b>Nachfragen erlauben:</b> „Stell mir erst 3 Fragen“ verbessert fast jede Aufgabe.</li></ul>'
 '<div class="warn"><b>Wichtig:</b> Sprachmodelle können sich irren und Fakten erfinden '
 '(„Halluzinationen“). Prüfe Termine, Rechts-, Geld- und Gesundheitsthemen immer nach. '
 'Gib keine sensiblen persönlichen Daten in Chatbots ein.</div>'
 '<h3>Inhalt</h3><ol>%s</ol>'
 % (total, ''.join('<li>%s (%d Prompts)</li>' % (esc(c), len(p)) for c, p in CATS)))

pages = [intro]
n = 0
for cat, prompts in CATS:
    items = ''
    for title, prompt, why in prompts:
        n += 1
        items += ('<div class="pcard"><div class="ptitle"><span class="pnum">%d</span>%s</div>'
                  '<div class="pbox">%s</div>'
                  '<div class="pwhy"><b>Warum das wirkt:</b> %s</div></div>'
                  % (n, esc(title), esc(prompt), esc(why)))
    pages.append('<h2>%s</h2>' % esc(cat) + items)

extra = '''
.pcard{border:1px solid #d9dfe9;border-radius:8px;padding:3mm 4mm;margin-bottom:3mm;break-inside:avoid}
.ptitle{font-weight:800;color:#093a6a;font-size:10.5pt;margin-bottom:1.5mm}
.pnum{display:inline-block;background:#1d6bc0;color:#fff;border-radius:4px;font-size:8pt;padding:0.5mm 1.8mm;margin-right:2.5mm;vertical-align:1px}
.pbox{background:#f1f5f9;border:1px solid #e2e8f0;border-radius:5px;padding:2.5mm 3mm;font-size:9pt;font-family:"Liberation Mono",monospace;white-space:pre-wrap}
.pwhy{font-size:8.3pt;color:#4a4e5c;margin-top:1.5mm}
'''

logo = logo_inline(os.path.join(ROOT, 'content', 'branding', 'logo.svg'))
html_doc = render('Intelligenz Welt', 'Prompt-Sammlung', TODAY,
                  'Prompt-Bibliothek Alltag',
                  '%d Prompts für Alltag, Lernen und Hobby – kopieren, anpassen, fertig. '
                  'Mit kurzen Erklärungen, warum sie wirken.' % total,
                  pages, impressum_page(), extra, logo_svg=logo)
hp = os.path.join(OUT, 'iw-prompt-bibliothek-alltag-testversion.html')
pp = os.path.join(OUT, 'iw-prompt-bibliothek-alltag-testversion.pdf')
open(hp, 'w').write(html_doc)
to_pdf(hp, pp)
print('OK pdf', os.path.getsize(pp))

# Plain-text companion file
lines = ['PROMPT-BIBLIOTHEK ALLTAG – Intelligenz Welt (TESTVERSION, interner Test, kein Verkauf)',
         'Stand %s · %d Prompts · intelligenz-welt.de' % (TODAY, total), '']
n = 0
for cat, prompts in CATS:
    lines += ['=' * 60, cat.upper(), '=' * 60, '']
    for title, prompt, why in prompts:
        n += 1
        lines += ['%d. %s' % (n, title), prompt, 'Warum das wirkt: ' + why, '']
lines += ['-' * 60,
          'Testversion: interner Testlauf, nicht zum Verkauf bestimmt.',
          'Impressum: Philipp Paulik, Mozartstraße 1, 53819 Neunkirchen-Seelscheid, philipp.l.paulik@gmail.com']
tp = os.path.join(OUT, 'iw-prompt-bibliothek-alltag-testversion.txt')
open(tp, 'w').write('\n'.join(lines))
print('OK txt', os.path.getsize(tp))
