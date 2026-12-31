"""Anthropic-Schwerpunktseiten für Intelligenz Welt (deutsch).

Baut vier Seiten, die den Suchintentionen aus der Search-Console-Auswertung
folgen (Unternehmen, IPO/Aktie, Modelle, FAQ) und die bestehenden Seiten
/unternehmen/anthropic/, /ki-modelle/claude-* und die IPO-Artikel verlinken.

Alle Angaben sind mit Quelle und Abrufdatum versehen. Eigene Rechnungen sind
als solche gekennzeichnet. Wird aus site/build.py nach build_platform gerufen.
"""
import json
from pathlib import Path
from html import escape as e

STAMP = '2026-12-31'
BASE = 'https://intelligenz-welt.de'
SRC = {
    'ir-quote': ('Anthropic Investor Relations: Stock Quote (Abruf 31.12.2026)', 'https://investor.anthropic.com/stock-quote/stock-quote/default.aspx'),
    'ir': ('Anthropic Investor Relations (Abruf 31.12.2026)', 'https://investor.anthropic.com/'),
    'stockanalysis': ('StockAnalysis: Anthropic, PBC (ANT) Kurs- und Kennzahlenseite (Abruf 31.12.2026)', 'https://stockanalysis.com/stocks/ant/'),
    'prospekt': ('Anthropic: Prospekt (Form 424B4) vom 18.11.2026', 'https://ipo.anthropic.com/documents/us/prospectus.pdf'),
    'sec-424b4': ('SEC: Anthropic, PBC Form 424(b)(4) vom 18.11.2026', 'https://www.sec.gov/Archives/edgar/data/2130357/000162828026074944/anthropicpbc-424b4.htm'),
    'cap-table': ('StockAnalysis: Amazon and Google will own 28.4% of Anthropic after its IPO (18.11.2026)', 'https://stockanalysis.com/news/amazon-google-own-28-percent-anthropic-ipo/'),
    'opus56': ('Anthropic: Introducing Claude Opus 5.6 and Claude Sonnet 5.6 (21.12.2026)', 'https://www.anthropic.com/news/claude-opus-5-6'),
    'pricing': ('Anthropic: Plans & pricing (Abruf 31.12.2026)', 'https://www.anthropic.com/pricing'),
    'company': ('Anthropic: Company (Abruf 31.12.2026)', 'https://www.anthropic.com/company'),
    'wikipedia': ('Wikipedia: Anthropic (Abruf 31.12.2026)', 'https://en.wikipedia.org/wiki/Anthropic'),
}


def src(key, note=None):
    label, url = SRC[key]
    return '<li><a href="%s" rel="noopener">%s</a>%s</li>' % (e(url), e(label), (' – ' + e(note)) if note else '')


def quellen(keys, extra=()):
    return ('<section class="iwl-more" id="quellen"><h2>Quellen</h2><ol class="iwl-src">'
            + ''.join(src(k) for k in keys) + ''.join(extra) + '</ol>'
            '<p class="iwl-help">Kurs- und Kennzahlenangaben beziehen sich auf den 31. Dezember 2026, '
            'Kurse können sich während des Handelstags ändern. Eigene Rechnungen sind im Text gekennzeichnet.</p></section>')


def weiterlesen(items):
    return ('<nav class="iwl-more" aria-label="Weiterlesen"><h2>Weiterlesen</h2><ul>'
            + ''.join('<li><a href="%s">%s</a>%s</li>' % (e(u), e(t), (' – ' + e(d)) if d else '') for u, t, d in items)
            + '</ul></nav>')


def breadcrumb(path, label, parent=('', 'Start')):
    items = [('', 'Intelligenz Welt')] + ([('/anthropic/', 'Anthropic')] if path != '/anthropic/' else []) + [(path, label)]
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i, 'name': name, 'item': BASE + p} for i, (p, name) in enumerate(items, 1)]}


def faq_ld(pairs):
    return {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in pairs]}


def faq_block(pairs):
    return ('<section id="faq"><h2>Häufige Fragen</h2>'
            + ''.join('<h3>%s</h3><p>%s</p>' % (e(q), a) for q, a in pairs) + '</section>')


HUB_PATH = '/anthropic/'
HUB_TITLE = 'Anthropic: Unternehmen, Modelle und IPO im Überblick'
HUB_DESC = ('Was ist Anthropic, wem gehört das Unternehmen, welche Claude-Modelle gibt es und wie lief der '
            'Börsengang? Der Überblick mit Zahlen, Quellen und Stand 31. Dezember 2026.')
HUB_ANSWER = ('Anthropic ist ein US-amerikanisches KI-Unternehmen aus San Francisco und Entwickler der Claude-Modelle. '
              'Seit dem 19. November 2026 ist es unter dem Kürzel ANT an der Nasdaq börsennotiert, der Zeichnungspreis '
              'lag bei 83 US-Dollar. Amazon und Google halten zusammen rund 28 Prozent des Kapitals, die Mehrheit der '
              'Stimmrechte liegt bei den Gründern und einem treuhänderischen Aufsichtsgremium.')

HUB_FACTS = (
    ('Was ist Anthropic?', 'KI-Unternehmen (Public Benefit Corporation), Entwickler von Claude'),
    ('Gegründet', 'Januar 2021 in San Francisco, von ehemaligen OpenAI-Mitarbeitern'),
    ('Sitz', '500 Howard Street, San Francisco, Kalifornien'),
    ('Bekannt für', 'Claude, Claude Code, Claude Design, Claude Duet'),
    ('Börse', 'Nasdaq, Kürzel ANT, erster Handelstag 19. November 2026'),
    ('Zeichnungspreis', '83 US-Dollar je Aktie (18. November 2026)'),
    ('Kurs am 31.12.2026', 'rund 146 US-Dollar (Intraday, IR-Seite und StockAnalysis)'),
    ('Umsatz 2026', '33,24 Milliarden US-Dollar (Geschäftsjahr 2026, Wikipedia/SEC-Angaben)'),
    ('Mitarbeitende', 'rund 5.300 (September 2026)'),
    ('Eigentümer', 'Amazon 14,7 %, Google 13,7 %, sieben Gründer zusammen 12,8 %'),
)


def hub_body():
    facts = ''.join('<tr><th scope="row">%s</th><td>%s</td></tr>' % (e(k), e(v)) for k, v in HUB_FACTS)
    return ('<main class="w iwl"><article class="art iwl-article">'
            '<nav aria-label="Brotkrumen"><a href="/">Start</a> / <a href="/unternehmen/">Unternehmen</a> / Anthropic</nav>'
            '<h1>Anthropic: Unternehmen, Modelle und Börsengang</h1>'
            '<p class="meta">Stand: <time datetime="%s">31. Dezember 2026</time></p>'
            '<p class="iwl-answer">%s</p>'
            '<div class="tw"><table class="iwl-facts"><caption>Anthropic in Zahlen</caption><tbody>%s</tbody></table></div>'
            '<section id="was-ist-anthropic"><h2>Was ist Anthropic?</h2>'
            '<p>Anthropic entwickelt große Sprachmodelle und vertreibt sie als Chat-Anwendung, über eine API und als '
            'Programmierwerkzeug. Das Unternehmen bezeichnet sich selbst als Public Benefit Corporation: Der '
            'Gesellschaftszweck ist laut Satzung nicht allein der Gewinn, sondern auch der Nutzen für die Allgemeinheit. '
            'Gegründet wurde Anthropic im Januar 2021 von Dario Amodei (heute CEO), Daniela Amodei (Präsidentin und '
            'Aufsichtsratsvorsitzende), Jared Kaplan, Jack Clark, Chris Olah, Ben Mann, Sam McCandlish und Tom Brown, '
            'die zuvor bei OpenAI arbeiteten.</p>'
            '<p>Der Name steht für zwei Dinge, die in der Berichterstattung oft vermischt werden: ein Forschungsinstitut '
            'für KI-Sicherheit und ein kommerzieller Anbieter von Modellen. Ein Sicherheitsanspruch im eigenen '
            'Leitbild ist kein unabhängiger Nachweis dafür, dass ein Modell für jeden Einsatz geeignet ist.</p></section>'
            '<section id="wem-gehoert-anthropic"><h2>Wem gehört Anthropic?</h2>'
            '<p>Nach dem Börsengang hält Amazon 14,7 Prozent des Kapitals, Google 13,7 Prozent. Beide Positionen bestehen '
            'aus stimmrechtslosen Class-N-Aktien, Amazon und Google können über ihre Beteiligung also nicht die '
            'Unternehmensführung bestimmen. Die sieben Gründer halten zusammen 12,8 Prozent, kontrollieren aber über eine '
            'Class-F-Aktie 50,1 Prozent der Stimmrechte.</p>'
            '<p>Hinzu kommt eine Besonderheit der Satzung: Der Long-Term Benefit Trust bestellt über eine eigene '
            'Aktiengattung (Class T) die Mehrheit des Verwaltungsrats. Dieses Gremium soll langfristige öffentliche '
            'Interessen in die Aufsicht einbringen. Es ist keine staatliche Aufsicht und keine Zertifizierung der Modelle.'
            ' <a href="/anthropic/ipo/#eigentuemer">Details zur Aktionärsstruktur</a></p></section>'
            '<section id="modelle"><h2>Welche Modelle bietet Anthropic an?</h2>'
            '<p>Die Claude-Familie ist nach Aufwand gestaffelt. Im Dezember 2026 sind Claude Opus 5.6 und Claude Sonnet 5.6 '
            'die aktuellen Modelle; beide wurden am 21. Dezember 2026 vorgestellt und kosten je Token dasselbe wie ihre '
            'Vorgänger. Daneben stehen Fable 5.2 und Mythos 5.2 für Aufgaben mit besonders sensiblen Fähigkeiten sowie '
            'Haiku 5.5 für hohe Stückzahlen. Eine vollständige Übersicht mit Preisen, Kontextgrenzen und Einsatzfeldern '
            'steht auf der <a href="/anthropic/modelle/">Modellübersicht</a>.</p>'
            '<table><caption>Claude-Modelle im Überblick (Stand 31.12.2026)</caption><thead><tr><th>Modell</th>'
            '<th>Preis je Million Tokens (Eingabe/Ausgabe)</th><th>Typischer Einsatz</th></tr></thead><tbody>'
            '<tr><td>Claude Opus 5.6</td><td>4 / 20 US-Dollar</td><td>Komplexe Programmier- und Wissensarbeit, visuelle Aufgaben</td></tr>'
            '<tr><td>Claude Sonnet 5.6</td><td>2 / 10 US-Dollar</td><td>Alltagsarbeit, Berichte, Reviews, hohe Stückzahlen</td></tr>'
            '<tr><td>Claude Fable 5.2</td><td>8 / 40 US-Dollar</td><td>Freigegebene Fähigkeiten mit zusätzlichen Schutzstufen</td></tr>'
            '<tr><td>Claude Haiku 5.5</td><td>0,10 / 0,50 US-Dollar (bis 100.000 Token Prompt)</td><td>Klassifikation und kurze Antworten in großer Zahl</td></tr>'
            '</tbody></table>'
            '<p class="iwl-help">Preise laut Anthropic-Preisliste; Cache- und Batch-Raten weichen ab. '
            '<a href="/anthropic/modelle/">Zur Modellübersicht mit allen Angaben</a></p></section>'
            '<section id="ipo"><h2>Börsengang und Aktie</h2>'
            '<p>Anthropic hat am 18. November 2026 den Zeichnungspreis auf 83 US-Dollar je Aktie festgelegt, nach einer '
            'zuvor genannten Spanne von 70 bis 78 Dollar. Der Handel an der Nasdaq begann am 19. November 2026, die Aktie '
            'eröffnete bei 111,50 Dollar und schloss den ersten Tag bei 97,17 Dollar. Am 31. Dezember 2026 notierte ANT '
            'intraday bei rund 146 Dollar, die 52-Wochen-Spanne reicht von 73,85 bis 161,87 Dollar.</p>'
            '<p>Die Aktie ist keine reine Wette auf das Modellgeschäft: Rechenzentrums-Verpflichtungen in dreistelliger '
            'Milliardenhöhe und ein hoher Kapitalbedarf stehen einem schnell wachsenden Umsatz gegenüber. '
            '<a href="/anthropic/ipo/">Zum IPO-Schwerpunkt mit S-1-Zahlen, Bewertung und Risiken</a></p></section>'
            '<section id="abos"><h2>Abos und Preise</h2>'
            '<p>Privatkunden zahlen bei Claude je nach Nutzung: Der Free-Plan kostet nichts, Pro 17 US-Dollar im Monat bei '
            'Jahreszahlung (200 Dollar vorab) oder 20 Dollar monatlich, Max 100 Dollar und Ultra 200 Dollar im Monat. '
            'Ultra hebt für verifizierte Konten das 5-Stunden-Limit auf und erhöht das wöchentliche Kontingent auf das '
            'Zehnfache von Pro. Wer über die API arbeitet, zahlt pro Token und nicht pro Monat.</p></section>'
            '<section id="grenzen"><h2>Was dieser Überblick nicht leistet</h2>'
            '<p>Intelligenz Welt hat keine Modelle selbst getestet, keine Rechnung von Anthropic erhalten und keine '
            'Kursprognose erstellt. Alle Leistungsangaben zu Modellen sind Herstellerangaben. Kennzahlen aus dem Prospekt '
            'sind Stichtagsangaben und können sich mit dem nächsten Quartalsbericht ändern.</p></section>'
            '%s'
            '%s'
            '%s</article></main>'
            % (STAMP, HUB_ANSWER, facts, faq_block(HUB_FAQ), quellen(('company', 'wikipedia', 'ir-quote', 'stockanalysis', 'pricing', 'prospekt')),
               weiterlesen((
                   ('/anthropic/ipo/', 'Anthropic-IPO: Zeichnungspreis, S-1 und Aktie', 'Alle Zahlen zum Börsengang'),
                   ('/anthropic/modelle/', 'Claude-Modelle im Vergleich', 'Preise, Kontext und Abos'),
                   ('/unternehmen/anthropic/', 'Anthropic im Unternehmens-Porträt', 'Governance und Sicherheitsforschung'),
                   ('/ki-modelle/claude-opus-5-5/', 'Claude Opus 5.5 im Porträt', 'Vorgängermodell mit Quellen'),
                   ('/artikel/anthropic-ipo-preisspanne-70-78-dollar/', 'Vom 70-78-Dollar-Korridor zum Ausgabepreis', 'Wie die Spanne zustande kam'),
                   ('/artikel/claude-fable-abo-limits-wann-lohnt-es-sich/', 'Fable im Abo: wann es sich lohnt', 'Nutzungsgrenzen im Alltag'),
               ))))


HUB_FAQ = (
    ('Was ist Anthropic einfach erklärt?',
     'Anthropic ist ein US-amerikanisches Unternehmen, das KI-Modelle entwickelt und unter dem Namen Claude verkauft. '
     'Bekannt wurde es mit Forschung zu KI-Sicherheit und mit Modellen, die vor allem im Programmier- und Büroalltag genutzt werden.'),
    ('Wem gehört Anthropic?',
     'Nach dem Börsengang halten Amazon 14,7 Prozent und Google 13,7 Prozent des Kapitals, beide ohne Stimmrecht. '
     'Die sieben Gründer halten zusammen 12,8 Prozent, kontrollieren aber 50,1 Prozent der Stimmrechte; der Long-Term '
     'Benefit Trust bestellt die Mehrheit des Verwaltungsrats.'),
    ('Ist Anthropic eine Aktie?',
     'Ja. Anthropic ist seit dem 19. November 2026 an der Nasdaq unter dem Kürzel ANT börsennotiert. Der Zeichnungspreis '
     'lag bei 83 US-Dollar, am 31. Dezember 2026 notierte die Aktie bei rund 146 US-Dollar.'),
    ('Welches Claude-Modell ist das beste?',
     'Für anspruchsvolle Programmier- und Analysearbeit nennt Anthropic Claude Opus 5.6, für Alltagsaufgaben und hohe '
     'Stückzahlen Claude Sonnet 5.6. Welches Modell im eigenen Verfahren besser ist, lässt sich nur mit eigenen Testaufgaben klären.'),
)


IPO_PATH = '/anthropic/ipo/'
IPO_TITLE = 'Anthropic-IPO: Zeichnungspreis 83 Dollar, Spanne, Bewertung, Aktie'
IPO_DESC = ('Anthropic ging am 19. November 2026 als ANT an die Nasdaq: Zeichnungspreis 83 US-Dollar, vorherige Spanne '
            '70 bis 78 Dollar, S-1-Zahlen, Bewertung und Kursentwicklung bis Ende Dezember 2026.')
IPO_ANSWER = ('Der Anthropic-Börsengang wurde am 18. November 2026 auf 83 US-Dollar je Aktie festgelegt, nach einer '
              'ursprünglichen Spanne von 70 bis 78 Dollar. Der Handel an der Nasdaq begann am 19. November 2026 unter dem '
              'Kürzel ANT; der erste Schlusskurs lag bei 97,17 Dollar. Ende Dezember 2026 notierte die Aktie bei rund 146 Dollar.')

IPO_FAQ = (
    ('Wann war der Anthropic-Börsengang?',
     'Der Zeichnungspreis wurde am 18. November 2026 festgelegt, der erste Handelstag an der Nasdaq war der '
     '19. November 2026. Das Kürzel lautet ANT.'),
    ('Was war der Ausgabepreis von Anthropic?',
     '83 US-Dollar je Aktie. Die zuvor kommunizierte Preisspanne lag bei 70 bis 78 Dollar, der endgültige Preis damit '
     'oberhalb der Spanne.'),
    ('Wie hoch war Anthropic beim Börsengang bewertet?',
     'Aus 13,22 Milliarden Aktien und 83 Dollar ergibt sich eine Bewertung von rund 1,1 Billionen US-Dollar (eigene '
     'Rechnung auf Basis der Aktienzahl aus dem Prospekt). Ende Dezember 2026 liegt die Marktkapitalisierung bei rund '
     '2,0 Billionen Dollar.'),
    ('Wie hat sich die Anthropic-Aktie seit dem IPO entwickelt?',
     'Sie eröffnete am ersten Handelstag bei 111,50 Dollar, schloss bei 97,17 Dollar und stieg bis Ende Dezember 2026 auf '
     'rund 146 Dollar. Die 52-Wochen-Spanne reicht von 73,85 bis 161,87 Dollar.'),
)


def ipo_body():
    return ('<main class="w iwl"><article class="art iwl-article">'
            '<nav aria-label="Brotkrumen"><a href="/">Start</a> / <a href="/anthropic/">Anthropic</a> / IPO</nav>'
            '<h1>Anthropic-IPO: Zeichnungspreis, Spanne und Aktie</h1>'
            '<p class="meta">Stand: <time datetime="%s">31. Dezember 2026</time></p>'
            '<p class="iwl-answer">%s</p>'
            '<div class="tw"><table class="iwl-facts"><caption>Die wichtigsten Kennzahlen zum Börsengang</caption><tbody>'
            '<tr><th scope="row">Börse und Kürzel</th><td>Nasdaq, ANT (Class A)</td></tr>'
            '<tr><th scope="row">Erster Handelstag</th><td>19. November 2026</td></tr>'
            '<tr><th scope="row">Zeichnungspreis (Ausgabepreis)</th><td>83,00 US-Dollar je Aktie, festgelegt am 18. November 2026</td></tr>'
            '<tr><th scope="row">Ursprüngliche Preisspanne</th><td>70,00 bis 78,00 US-Dollar</td></tr>'
            '<tr><th scope="row">Eröffnungskurs am ersten Tag</th><td>111,50 US-Dollar</td></tr>'
            '<tr><th scope="row">Schlusskurs am ersten Tag</th><td>97,17 US-Dollar (rund 17 Prozent über dem Ausgabepreis)</td></tr>'
            '<tr><th scope="row">Kurs am 31. Dezember 2026</th><td>rund 146 US-Dollar (Intraday)</td></tr>'
            '<tr><th scope="row">52-Wochen-Spanne</th><td>73,85 bis 161,87 US-Dollar</td></tr>'
            '<tr><th scope="row">Angebotene Aktien</th><td>825 Millionen Class-A-Aktien laut Prospektdeckblatt</td></tr>'
            '<tr><th scope="row">Bruttoerlös (eigene Rechnung)</th><td>rund 68,5 Milliarden US-Dollar (825 Mio. × 83 Dollar)</td></tr>'
            '</tbody></table></div>'
            '<section id="termin"><h2>Termin und Ablauf</h2>'
            '<p>Anthropic hat den Börsenprospekt am 26. Oktober 2026 bei der US-Börsenaufsicht SEC eingereicht und am '
            '2. November 2026 nachgebessert. Die Preisspanne von 70 bis 78 Dollar stand in den Unterlagen der '
            'Vermarktungsphase. Am 18. November 2026 wurde der Preis auf 83 Dollar festgelegt, einen Tag später startete '
            'der Handel. Der erste Schlusskurs von 97,17 Dollar entsprach einem Plus von rund 17 Prozent gegenüber dem '
            'Ausgabepreis.</p>'
            '<p><a href="/artikel/anthropic-ipo-preisspanne-70-78-dollar/">Wie aus der Spanne von 70 bis 78 Dollar ein '
            'Ausgabepreis von 83 Dollar wurde</a> – Analyse vom 12. November 2026, aktualisiert am 7. Dezember 2026.</p></section>'
            '<section id="zahlen"><h2>Was im S-1 steht: Umsatz, Verlust, Run Rate</h2>'
            '<table><caption>Kennzahlen aus Prospekt und Geschäftsberichten</caption><thead><tr><th>Kennzahl</th>'
            '<th>Wert</th><th>Zeitraum</th></tr></thead><tbody>'
            '<tr><td>Umsatz</td><td>17,0 Mrd. US-Dollar</td><td>3. Quartal 2026</td></tr>'
            '<tr><td>Umsatz</td><td>33,2 Mrd. US-Dollar</td><td>Januar bis September 2026</td></tr>'
            '<tr><td>Umsatz</td><td>33,24 Mrd. US-Dollar</td><td>Geschäftsjahr 2026</td></tr>'
            '<tr><td>Umsatz</td><td>4,59 Mrd. US-Dollar</td><td>Geschäftsjahr 2025</td></tr>'
            '<tr><td>Jahresfehlbetrag</td><td>-41,97 Mrd. US-Dollar</td><td>Geschäftsjahr 2025</td></tr>'
            '<tr><td>Run Rate (Unternehmensangabe)</td><td>rund 81 Mrd. US-Dollar annualisiert</td><td>Ende Oktober 2026</td></tr>'
            '</tbody></table>'
            '<p>Die Run Rate ist keine Umsatzprognose und keine Bilanzkennzahl: Sie rechnet den Umsatz eines kurzen '
            'Zeitraums auf zwölf Monate hoch. Für Ende 2026 kursieren Schätzungen zwischen 77,5 und über 100 Milliarden '
            'Dollar; diese Zahlen stammen von Analysten und Datendiensten, nicht von Anthropic, und sind nicht bestätigt. '
            'Wer Umsatz, Run Rate und Buchungen vermischt, überschätzt oder unterschätzt das Geschäft um Milliarden.</p>'
            '<p>Dem schnellen Umsatzwachstum stehen hohe Verpflichtungen gegenüber: Im Prospekt stehen Zusagen für '
            'Rechenleistung in dreistelliger Milliardenhöhe. Sie sind der Grund, warum das Unternehmen trotz wachsender '
            'Erlöse einen erheblichen Kapitalbedarf hat.</p></section>'
            '<section id="eigentuemer"><h2>Aktionäre und Stimmrechte</h2>'
            '<p>Nach Abschluss des Börsengangs hält Amazon 14,7 Prozent des Kapitals, Google 13,7 Prozent. Zusammen sind '
            'das 28,4 Prozent – vor der Verwässerung durch die neuen Aktien waren es rund 30 Prozent. Beide Beteiligungen '
            'bestehen aus stimmrechtslosen Class-N-Aktien.</p>'
            '<table><caption>Größte Anteilseigner nach dem IPO</caption><thead><tr><th>Halter</th><th>Anteil am Kapital</th>'
            '<th>Stimmrechte</th></tr></thead><tbody>'
            '<tr><td>Amazon</td><td>14,7 %%</td><td>keine</td></tr>'
            '<tr><td>Google (Alphabet)</td><td>13,7 %%</td><td>keine</td></tr>'
            '<tr><td>Sieben Gründer zusammen</td><td>12,8 %%</td><td>50,1 %% über eine Class-F-Aktie</td></tr>'
            '<tr><td>Long-Term Benefit Trust</td><td>eine Class-T-Aktie</td><td>bestellt die Mehrheit des Verwaltungsrats</td></tr>'
            '</tbody></table>'
            '<p>Das Kapital besteht laut Prospekt aus rund 13,22 Milliarden Aktien: 7,58 Milliarden Class A mit Stimmrecht, '
            '5,64 Milliarden Class N ohne Stimmrecht sowie je einer Class-T- und Class-F-Aktie. Die Kontrolle liegt damit '
            'nicht bei den größten Geldgebern, sondern bei den Gründern und dem Trust.</p></section>'
            '<section id="aktie"><h2>Die Aktie nach dem IPO</h2>'
            '<p>ANT ist eine der schwankungsreichsten Aktien des Jahres 2026: Zwischen dem Tief von 73,85 Dollar und dem '
            'Hoch von 161,87 Dollar liegt mehr als eine Verdopplung. Am 31. Dezember 2026 notierte die Aktie am Vormittag '
            '(US-Ostküste) bei rund 146 Dollar und damit unter dem Schlusskurs des Vortags von 153,37 Dollar.</p>'
            '<p>Aus 13,68 Milliarden ausstehenden Aktien und rund 146 Dollar ergibt sich eine Marktkapitalisierung von etwa '
            '2,0 Billionen Dollar (eigene Rechnung). Diese Zahl bewegt sich mit jedem Kurs und ist kein Unternehmenswert '
            'im Sinne der Bilanz.</p>'
            '<p>Die Aktie ist kein Ersatz für eine Anlageberatung. Wer sie kauft, kauft ein Unternehmen mit hohem Wachstum, '
            'hohen Verpflichtungen und einer Bewertung, die viel Zukunftserwartung enthält.</p></section>'
            '<section id="risiken"><h2>Was Anleger und Leser prüfen sollten</h2>'
            '<ul><li>Verpflichtungen für Rechenleistung und deren Laufzeiten im Prospekt, nicht nur die Umsatzzeile.</li>'
            '<li>Der Unterschied zwischen Umsatz, Run Rate und Buchungen – die drei Zahlen liegen Milliarden auseinander.</li>'
            '<li>Verwässerung durch Aktienprogramme und Nachplatzierungen.</li>'
            '<li>Abhängigkeit von wenigen großen Kunden und von Cloud-Partnern.</li>'
            '<li>Regulatorische Verfahren und Kartellprüfungen, die Beteiligungen und Partnerschaften betreffen.</li></ul></section>'
            '%s%s%s</article></main>'
            % (STAMP, IPO_ANSWER, faq_block(IPO_FAQ),
               quellen(('ir-quote', 'stockanalysis', 'prospekt', 'sec-424b4', 'cap-table', 'wikipedia')),
               weiterlesen((
                   ('/anthropic/', 'Anthropic: der Überblick', 'Unternehmen, Modelle, Eigentümer'),
                   ('/anthropic/modelle/', 'Claude-Modelle und Abos', 'Was die Modelle kosten'),
                   ('/artikel/anthropic-ipo-preisspanne-70-78-dollar/', 'Die Preisspanne von 70 bis 78 Dollar', 'Analyse mit Quellen'),
                   ('/artikel/anthropic-ant-erster-handelstag-17-prozent/', 'Der erste Handelstag', 'Eröffnung 111,50, Schluss 97,17 Dollar'),
                   ('/artikel/anthropic-s1-eingereicht-nasdaq-ant/', 'Die S-1-Einreichung', 'Was im Prospekt stand'),
                   ('/artikel/anthropic-ipo-s1-nachtrag-compute-zusagen/', 'Nachtrag zu den Compute-Zusagen', 'Was sich vor dem IPO änderte'),
               ))))


MOD_PATH = '/anthropic/modelle/'
MOD_TITLE = 'Claude-Modelle im Überblick: Opus 5.6, Sonnet 5.6, Fable 5.2, Haiku 5.5'
MOD_DESC = ('Welche Claude-Modelle gibt es, was kosten sie und welches passt zu welcher Aufgabe? Übersicht mit Preisen je '
            'Million Tokens, Kontextgrenzen und Abos (Free, Pro, Max, Ultra), Stand 31. Dezember 2026.')
MOD_ANSWER = ('Anthropic führt im Dezember 2026 vier Modelllinien: Claude Opus 5.6 für anspruchsvolle Programmier- und '
              'Wissensarbeit (4/20 US-Dollar je Million Tokens), Claude Sonnet 5.6 für Alltagsarbeit und hohe Stückzahlen '
              '(2/10 Dollar), Claude Fable 5.2 für freigegebene Fähigkeiten mit zusätzlichen Schutzstufen (8/40 Dollar) und '
              'Claude Haiku 5.5 für Klassifikation und kurze Antworten (ab 0,10/0,50 Dollar).')

MOD_ROWS = (
    ('Claude Opus 5.6', '21.12.2026', '1 Mio.', '128.000', '4 / 20', 'Komplexe Programmier-, Wissens- und visuelle Aufgaben'),
    ('Claude Sonnet 5.6', '21.12.2026', '1 Mio.', '128.000', '2 / 10', 'Alltagsarbeit, Berichte, Reviews; Standardmodell im Free-Plan'),
    ('Claude Opus 5.5', 'vor 12/2026', '1 Mio.', '128.000', '4 / 20', 'Vorgänger von Opus 5.6, gleicher Preis'),
    ('Claude Sonnet 5.5', 'vor 12/2026', '1 Mio.', '128.000', '2 / 10', 'Vorgänger von Sonnet 5.6'),
    ('Claude Fable 5.2', '09.11.2026', 'k. A.', 'k. A.', '8 / 40', 'Freigegebene Fähigkeiten, zusätzliche Schutzstufen'),
    ('Claude Mythos 5.2', '09.11.2026', 'k. A.', 'k. A.', '8 / 40', 'Gleiches Basismodell wie Fable 5.2, für geprüfte Organisationen'),
    ('Claude Fable 5.1', 'vor 11/2026', 'k. A.', 'k. A.', '10 / 50', 'Vorgängergeneration, teurer als 5.2'),
    ('Claude Haiku 5.5', 'vor 12/2026', '1 Mio.', '128.000', '0,10 / 0,50', 'Klassifikation, Extraktion, Routing; ab 100.000 Token Prompt 0,50 / 2,50'),
)

MOD_FAQ = (
    ('Welches Claude-Modell ist das beste?',
     'Für anspruchsvolle Programmier- und Analysearbeit empfiehlt Anthropic Claude Opus 5.6, für Alltagsaufgaben Claude '
     'Sonnet 5.6 und für hohe Stückzahlen Claude Haiku 5.5. Ob ein Modell im eigenen Verfahren besser ist, zeigt nur ein '
     'eigener Test mit typischen Aufgaben.'),
    ('Was kostet Claude?',
     'Über die API kostet Opus 5.6 vier US-Dollar je Million Eingabetokens und 20 Dollar je Million Ausgabetokens. '
     'Sonnet 5.6 liegt bei 2 und 10 Dollar, Haiku 5.5 ab 0,10 und 0,50 Dollar. Im Abo kostet Pro 17 Dollar im Monat bei '
     'Jahreszahlung, Max 100 Dollar und Ultra 200 Dollar.'),
    ('Was ist der Unterschied zwischen Opus, Sonnet und Haiku?',
     'Die Namen stehen für unterschiedliche Aufwandsklassen: Opus ist das größte und teuerste Modell, Sonnet die Mitte, '
     'Haiku das kleinste und schnellste. Alle drei arbeiten mit derselben API, unterscheiden sich aber in Preis, '
     'Geschwindigkeit und Grenzen.'),
    ('Was ist Claude Fable?',
     'Fable ist eine Modelllinie, die Anthropic nur mit zusätzlichen Schutzstufen und für freigegebene Nutzung herausgibt. '
     'Fable 5.2 teilt sich das Basismodell mit Mythos 5.2 und kostet 8 beziehungsweise 40 Dollar je Million Tokens.'),
    ('Gibt es noch das 5-Stunden-Limit?',
     'Im Free-, Pro- und Max-Abo gilt weiterhin ein Nutzungsfenster von fünf Stunden. Im Ultra-Abo (200 Dollar monatlich) '
     'entfällt es für verifizierte Konten; dort zählt ein wöchentliches Kontingent.'),
)


def modelle_body():
    rows = ''.join(
        '<article class="iwl-model"><h3>%s</h3><dl>'
        '<dt>Veröffentlicht</dt><dd>%s</dd><dt>Kontext</dt><dd>%s</dd>'
        '<dt>Max. Ausgabe</dt><dd>%s</dd><dt>USD je Mio. Tokens (Ein/Aus)</dt><dd>%s</dd>'
        '<dt>Typischer Einsatz</dt><dd>%s</dd></dl></article>' % tuple(e(x) for x in r)
        for r in MOD_ROWS)
    return ('<main class="w iwl"><article class="art iwl-article">'
            '<nav aria-label="Brotkrumen"><a href="/">Start</a> / <a href="/anthropic/">Anthropic</a> / Modelle</nav>'
            '<h1>Claude-Modelle im Überblick</h1>'
            '<p class="meta">Stand: <time datetime="%s">31. Dezember 2026</time></p>'
            '<p class="iwl-answer">%s</p>'
            '<div class="iwl-models">%s</div>'
            '<p class="iwl-help">k. A. = in dieser Übersicht nicht geprüft. Preise sind Standardraten; Cache-Treffer, '
            'Batch-Verarbeitung und lange Prompts werden anders abgerechnet.</p>'
            '<section id="neu"><h2>Was im Dezember 2026 neu ist</h2>'
            '<p>Am 21. Dezember 2026 hat Anthropic Claude Opus 5.6 und Claude Sonnet 5.6 vorgestellt. Beide Modelle bieten '
            'eine Million Kontexttokens und bis zu 128.000 Ausgabetokens, die Preise je Token bleiben gegenüber den '
            '5.5-Versionen gleich. Opus 5.6 ist laut Hersteller vor allem bei visuellen und räumlichen Aufgaben besser, '
            'Sonnet 5.6 ist das neue Standardmodell im kostenlosen Plan. Wer von 5.5 wechselt, sollte Aufbewahrungsfristen, '
            'Thinking-Einstellungen und Tokenverbrauch prüfen, weil sich die Rechnung trotz gleicher Rate ändern kann.</p></section>'
            '<section id="auswahl"><h2>Welches Modell für welche Aufgabe</h2>'
            '<ul><li><strong>Code und lange Dokumente:</strong> Opus 5.6. Teuer, aber für mehrstufige Arbeit gedacht.</li>'
            '<li><strong>Alltag, Berichte, Reviews:</strong> Sonnet 5.6. Deutlich günstiger, für die meisten Büroaufgaben ausreichend.</li>'
            '<li><strong>Massenverarbeitung:</strong> Haiku 5.5. Sinnvoll, wenn Millionen kurzer Anfragen anfallen.</li>'
            '<li><strong>Sensible Fähigkeiten:</strong> Fable 5.2 nur, wenn der Zugang freigegeben ist.</li></ul>'
            '<p>Ein Preisvergleich pro Token sagt wenig über Kosten pro Aufgabe. Ein Modell, das doppelt so viele Tokens '
            'verbraucht, ist trotz niedrigerer Rate nicht günstiger. Wer Kosten steuern will, misst an eigenen Aufgaben.</p></section>'
            '<section id="abos"><h2>Abos: Free, Pro, Max, Ultra</h2>'
            '<table><caption>Claude-Abos (Preise ohne Steuern)</caption><thead><tr><th>Plan</th><th>Preis</th>'
            '<th>Wichtigste Grenze</th></tr></thead><tbody>'
            '<tr><td>Free</td><td>0 US-Dollar</td><td>Begrenzte Nutzung alle 5 Stunden und pro Woche</td></tr>'
            '<tr><td>Pro</td><td>17 Dollar/Monat bei Jahreszahlung (200 Dollar vorab), sonst 20 Dollar</td><td>Mehr Nutzung, Claude Code und Duet enthalten</td></tr>'
            '<tr><td>Max</td><td>100 Dollar/Monat</td><td>Fünffaches Pro-Kontingent, Fable bis zur halben Wochengrenze</td></tr>'
            '<tr><td>Ultra</td><td>200 Dollar/Monat</td><td>Kein 5-Stunden-Limit für verifizierte Konten, zehnfaches Wochenkontingent</td></tr>'
            '</tbody></table>'
            '<p>Wer viel über die API arbeitet, fährt mit tokenbasierter Abrechnung oft günstiger als mit dem größten Abo. '
            'Wer lange Sitzungen am Stück braucht, kommt mit Ultra an die Grenzen der kleineren Pläne.</p></section>'
            '<section id="grenzen"><h2>Was diese Übersicht nicht sagt</h2>'
            '<p>Alle Leistungsangaben stammen von Anthropic. Intelligenz Welt hat die Modelle nicht selbst gemessen und '
            'keine Benchmarkläufe wiederholt. Kontextgrößen und Preise ändern sich mit jeder Generation; prüfe vor dem '
            'Einsatz die Preisliste des Anbieters.</p></section>'
            '%s%s%s</article></main>'
            % (STAMP, MOD_ANSWER, rows, faq_block(MOD_FAQ),
               quellen(('opus56', 'pricing', 'ir'), extra=(
                   '<li><a href="https://platform.claude.com/docs/de/models/haiku-5-5/overview" rel="noopener">Claude Platform Docs: Claude Haiku 5.5 (Abruf 31.12.2026)</a></li>',
                   '<li><a href="https://www.heise.de/news/Claude-Haiku-5-5-Anthropic-senkt-API-Preise-um-bis-zu-90-Prozent-11480214.html" rel="noopener">heise online: Preissenkung bei Claude Haiku 5.5</a></li>')),
               weiterlesen((
                   ('/anthropic/', 'Anthropic: der Überblick', 'Unternehmen, IPO, Eigentümer'),
                   ('/anthropic/ipo/', 'Anthropic-IPO', 'Zeichnungspreis und Aktie'),
                   ('/ki-modelle/claude-opus-5-5/', 'Claude Opus 5.5 im Porträt', 'Modellsteckbrief mit Quellen'),
                   ('/ki-modelle/claude-fable-5-1/', 'Claude Fable 5.1 im Porträt', 'Die Vorgängergeneration'),
                   ('/artikel/claude-5-6-preise/', 'Claude 5.6: Was Opus und Sonnet pro Token kosten', 'Preistabelle im Detail'),
                   ('/artikel/anthropic-ultra-max-20x-umbenannt-5-stunden-limit/', 'Aus Max 20x wird Ultra', 'Was sich am Abo änderte'),
               ))))


FAQ_PATH = '/anthropic/faq/'
FAQ_TITLE = 'Anthropic FAQ: Was ist Anthropic, wem gehört es, was kostet Claude?'
FAQ_DESC = ('Kurze Antworten zu den häufigsten Fragen über Anthropic: Unternehmen, Eigentümer, Börsengang, Modelle, '
            'Preise, Mitarbeiter und Datenaufbewahrung. Mit Quellen, Stand 31. Dezember 2026.')

FAQ_PAIRS = (
    ('Was ist Anthropic?',
     'Anthropic ist ein US-amerikanisches KI-Unternehmen aus San Francisco und entwickelt die Claude-Modelle. Gegründet '
     'wurde es im Januar 2021 von ehemaligen OpenAI-Mitarbeitern um Dario und Daniela Amodei. Seit November 2026 ist es '
     'als ANT an der Nasdaq börsennotiert. <a href="/anthropic/">Zum Überblick</a>'),
    ('Wem gehört Anthropic?',
     'Nach dem Börsengang halten Amazon 14,7 Prozent und Google 13,7 Prozent des Kapitals, beide über stimmrechtslose '
     'Class-N-Aktien. Die sieben Gründer halten zusammen 12,8 Prozent und kontrollieren über eine Class-F-Aktie 50,1 '
     'Prozent der Stimmrechte. Der Long-Term Benefit Trust bestellt die Mehrheit des Verwaltungsrats. '
     '<a href="/anthropic/ipo/#eigentuemer">Zur Aktionärsstruktur</a>'),
    ('Ist Anthropic an der Börse?',
     'Ja. Der Zeichnungspreis lag bei 83 US-Dollar je Aktie (18. November 2026), der erste Handelstag an der Nasdaq war '
     'der 19. November 2026 unter dem Kürzel ANT. Ende Dezember 2026 notierte die Aktie bei rund 146 Dollar. '
     '<a href="/anthropic/ipo/">Zum IPO-Schwerpunkt</a>'),
    ('Was macht Anthropic genau?',
     'Anthropic erforscht KI-Sicherheit und verkauft die daraus entstehenden Modelle: als Chat-Anwendung Claude, als API '
     'für Entwickler und als Werkzeuge wie Claude Code, Claude Design und Claude Duet. Das Unternehmen ist eine Public '
     'Benefit Corporation, also eine Gesellschaft mit einem satzungsmäßigen Gemeinwohlzweck.'),
    ('Welche Claude-Modelle gibt es?',
     'Aktuell sind Claude Opus 5.6 und Claude Sonnet 5.6 (beide 21. Dezember 2026), dazu Claude Fable 5.2, Claude Mythos '
     '5.2 und Claude Haiku 5.5. Ältere Versionen wie Opus 5.5 und Sonnet 5.5 bleiben über die API erreichbar. '
     '<a href="/anthropic/modelle/">Zur Modellübersicht</a>'),
    ('Was kostet Claude?',
     'Über die API kostet Opus 5.6 vier US-Dollar je Million Eingabetokens und 20 Dollar je Million Ausgabetokens, '
     'Sonnet 5.6 zwei und zehn Dollar, Haiku 5.5 ab 0,10 und 0,50 Dollar. Im Abo: Free kostenlos, Pro 17 Dollar im Monat '
     'bei Jahreszahlung, Max 100 Dollar, Ultra 200 Dollar.'),
    ('Wie viele Mitarbeiter hat Anthropic?',
     'Rund 5.300 (Stand September 2026). Der Hauptsitz ist 500 Howard Street in San Francisco.'),
    ('Wie lange speichert Anthropic Daten?',
     'Für Claude Opus 5.6 nennt Anthropic 30 Tage Aufbewahrung, mit Ausnahme für berechtigte Organisationen mit '
     'Zero-Data-Retention-Vereinbarung. Ob eine Organisation ZDR für ein bestimmtes Modell nutzen darf, muss sie vor dem '
     'Wechsel prüfen. <a href="/artikel/claude-opus-5-6-datenspeicherung/">Details zur Datenaufbewahrung</a>'),
)


def faq_body():
    return ('<main class="w iwl"><article class="art iwl-article">'
            '<nav aria-label="Brotkrumen"><a href="/">Start</a> / <a href="/anthropic/">Anthropic</a> / FAQ</nav>'
            '<h1>Anthropic: häufige Fragen</h1>'
            '<p class="meta">Stand: <time datetime="%s">31. Dezember 2026</time></p>'
            '<p class="iwl-answer">Anthropic ist ein börsennotiertes KI-Unternehmen aus San Francisco und Entwickler von '
            'Claude. Amazon und Google halten zusammen 28,4 Prozent des Kapitals ohne Stimmrecht, die Gründer und ein '
            'Treuhandgremium kontrollieren die Stimmrechte. Die wichtigsten Fragen und kurzen Antworten stehen unten.</p>'
            '%s'
            '<p class="iwl-help">Diese Antworten fassen zusammen, was die verlinkten Quellen belegen. Sie ersetzen keine '
            'Anlageberatung und keine Rechtsprüfung.</p>'
            '%s%s</article></main>'
            % (STAMP, faq_block(FAQ_PAIRS),
               quellen(('company', 'wikipedia', 'ir-quote', 'stockanalysis', 'pricing', 'cap-table', 'prospekt')),
               weiterlesen((
                   ('/anthropic/', 'Anthropic: der Überblick', 'Alle Themen auf einer Seite'),
                   ('/anthropic/ipo/', 'IPO und Aktie', 'Zeichnungspreis, Bewertung, Kurs'),
                   ('/anthropic/modelle/', 'Claude-Modelle', 'Preise und Abos'),
                   ('/unternehmen/anthropic/', 'Unternehmens-Porträt', 'Governance und Forschung'),
               ))))


PAGES = (
    (HUB_PATH, HUB_TITLE, HUB_DESC, hub_body, 'WebPage', HUB_FAQ),
    (IPO_PATH, IPO_TITLE, IPO_DESC, ipo_body, 'Article', IPO_FAQ),
    (MOD_PATH, MOD_TITLE, MOD_DESC, modelle_body, 'Article', MOD_FAQ),
    (FAQ_PATH, FAQ_TITLE, FAQ_DESC, faq_body, 'WebPage', FAQ_PAIRS),
)


def build(page, out, base=BASE):
    """Emit the four Anthropic pages and register them in the sitemap (idempotent)."""
    out = Path(out)
    paths = []
    for path, title, desc, body_fn, typ, pairs in PAGES:
        label = title.split(':')[0]
        primary = {'@context': 'https://schema.org', '@type': typ, '@id': base + path + '#page', 'url': base + path,
                   'name': title, 'description': desc, 'inLanguage': 'de-DE', 'dateModified': STAMP,
                   'publisher': {'@type': 'Organization', 'name': 'Intelligenz Welt', 'url': base}}
        if typ == 'Article':
            primary.update({'headline': title, 'datePublished': STAMP,
                            'author': {'@type': 'Organization', 'name': 'Intelligenz Welt', 'url': base + '/'},
                            'mainEntityOfPage': {'@type': 'WebPage', '@id': base + path}})
        if path == HUB_PATH:
            primary['about'] = {'@type': 'Organization', 'name': 'Anthropic, PBC', 'url': 'https://www.anthropic.com/'}
        page(path, title + ' | Intelligenz Welt', desc, body_fn(), [primary, breadcrumb(path, label), faq_ld(pairs)], typ=typ)
        paths.append(path)
    link_existing(out)
    sm = out / 'sitemap.xml'
    if sm.exists():
        xml = sm.read_text(encoding='utf-8')
        for path in paths:
            xml = xml.replace('<url><loc>%s%s</loc><lastmod>%s</lastmod></url>' % (base, path, STAMP), '')
        xml = xml.replace('</urlset>', ''.join(
            '<url><loc>%s%s</loc><lastmod>%s</lastmod></url>' % (base, path, STAMP) for path in paths) + '</urlset>')
        sm.write_text(xml, encoding='utf-8')
    print('IW Anthropic: %d Seiten (%s)' % (len(paths), ', '.join(paths)))
    return paths


LINK_TARGETS = (
    '/artikel/anthropic-ipo-preisspanne-70-78-dollar/',
    '/artikel/anthropic-ant-erster-handelstag-17-prozent/',
    '/artikel/anthropic-s1-eingereicht-nasdaq-ant/',
    '/artikel/claude-5-6-start/',
    '/artikel/claude-fable-abo-limits-wann-lohnt-es-sich/',
    '/artikel/anthropic-ultra-max-20x-umbenannt-5-stunden-limit/',
)


def link_existing(out):
    """Setzt einen Weiterlesen-Block in bestehende Seiten (idempotent, wie iw_reach.backlinks)."""
    out = Path(out)
    block = ('<aside class="iwl-more" aria-label="Anthropic-Schwerpunkt" data-iw-anthropic-link>'
             '<h2>Anthropic im Überblick</h2><ul>'
             '<li><a href="/anthropic/">Unternehmen, Modelle und Börsengang</a></li>'
             '<li><a href="/anthropic/ipo/">IPO: Zeichnungspreis, S-1 und Aktie</a></li>'
             '<li><a href="/anthropic/modelle/">Claude-Modelle und Preise</a></li></ul></aside>')
    for path in LINK_TARGETS:
        f = out / path.strip('/') / 'index.html'
        if not f.is_file():
            continue
        h = f.read_text(encoding='utf-8')
        if 'data-iw-anthropic-link' in h:
            continue
        if h.count('</article>') != 1:
            raise ValueError('Erwarte genau ein Artikel-Ende auf %s' % path)
        f.write_text(h.replace('</article>', block + '</article>', 1), encoding='utf-8')
