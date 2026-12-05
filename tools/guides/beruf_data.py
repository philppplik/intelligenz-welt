# -*- coding: utf-8 -*-
"""Inhalt: KI im Beruf: 12 praktische Arbeitsabläufe mit Beispielen (IW guide)."""

INTRO_PAGE = '''
<h2>Wie du diesen Guide nutzt</h2>
<p>Dieser Guide zeigt zwölf Arbeitsabläufe, in denen KI-Werkzeuge im Büroalltag konkret Zeit sparen:
E-Mails, Protokolle, Präsentationen, Tabellen, Recherche und mehr. Jeder Ablauf folgt demselben
Aufbau: kurze Einordnung, Schritt-für-Schritt-Anleitung, ein komplett ausgearbeitetes Beispiel mit
Prompt und Ergebnis, dazu die typischen Fallstricke.</p>
<p>Die Beispiele kannst du eins zu eins kopieren und mit deinen eigenen Inhalten füllen. Alles in
[eckigen Klammern] ersetzt du durch deine Angaben.</p>
<h3>Drei Regeln, die für alle zwölf Abläufe gelten</h3>
<ul>
<li><b>Interne Daten bleiben intern.</b> Kundennamen, Zahlen, Verträge oder Personaldaten gehören nicht
in ein öffentliches KI-Tool, solange dein Arbeitgeber das nicht ausdrücklich freigegeben hat. Viele
Unternehmen stellen dafür eigene, abgesicherte Zugänge (zum Beispiel Microsoft 365 Copilot oder ein
Firmen-Konto bei einem Modellanbieter). Frage nach, bevor du etwas einfügst.</li>
<li><b>Prüfen ist Teil des Workflows.</b> KI liefert Entwürfe, keine fertigen Entscheidungen. Zahlen,
Zitate, Namen und rechtliche Aussagen kontrollierst du immer gegen die Quelle.</li>
<li><b>Du bleibst verantwortlich.</b> Was du verschickst oder veröffentlichst, trägt deinen Namen,
auch wenn ein Entwurf von einer KI stammt.</li>
</ul>
<div class="merk"><b>Merksatz:</b> KI ist im Job ein sehr schneller, sehr geduldiger Praktikant.
Du gibst die Richtung vor, lieferst den Kontext und machst die Endkontrolle.</div>
'''

OVERVIEW_PAGE = '''<h3>Die zwölf Abläufe im Überblick</h3>
<table>
<thead><tr><th>#</th><th>Arbeitsablauf</th><th>Typischer Gewinn</th></tr></thead>
<tbody>
<tr><td>1</td><td>E-Mail-Antworten als Entwurf erzeugen</td><td>Minuten statt Formulierungsblockade</td></tr>
<tr><td>2</td><td>Lange Dokumente zusammenfassen</td><td>Kernaussagen in 2 Minuten statt 30 Seiten lesen</td></tr>
<tr><td>3</td><td>Meeting-Mitschnitt in Protokoll und Aufgaben verwandeln</td><td>Protokoll fast fertig statt neu tippen</td></tr>
<tr><td>4</td><td>Aus Stichpunkten eine Präsentation bauen</td><td>Struktur und Folienentwurf in einem Durchgang</td></tr>
<tr><td>5</td><td>Tabellenformeln und Auswertungen bauen lassen</td><td>Formel erklärt statt Foren durchsuchen</td></tr>
<tr><td>6</td><td>Recherche mit Quellenangaben</td><td>Überblick mit Belegen statt zehn offener Tabs</td></tr>
<tr><td>7</td><td>Ton und Stil eines Textes anpassen</td><td>Ein Text, mehrere Zielgruppen</td></tr>
<tr><td>8</td><td>Aus einem Inhalt viele Formate machen</td><td>Newsletter, Post und Kurzfassung aus einem Text</td></tr>
<tr><td>9</td><td>Kleine Automatisierungen ohne Programmierkenntnisse</td><td>Wiederkehrende Handgriffe laufen von allein</td></tr>
<tr><td>10</td><td>Übersetzen und fremdsprachige Mails meistern</td><td>Idiomatisch statt Wort für Wort</td></tr>
<tr><td>11</td><td>Eigene Dokumente befragen</td><td>Antwort mit Fundstelle statt Ordner wühlen</td></tr>
<tr><td>12</td><td>Weiterbildung mit Lernplan und Sparring</td><td>Struktur statt Zufallsvideos</td></tr>
</tbody></table>
<p class="mut">Die genannten Zeitangaben sind Praxisbeispiele aus typischen Bürosituationen, keine
Garantie. Wie viel du sparst, hängt von deiner Vorarbeit und deiner Prüfroutine ab.</p>
'''

# Jeder Ablauf: (nummer, kicker, titel, blocks)
# block-Typen: h3, p, ul, steps, merk, warn, note, ex=(prompt, ergebnis), tools=[(name, url)]
WORKFLOWS = [
(1, 'Kommunikation', 'E-Mail-Antworten als Entwurf erzeugen', [
 ('p', 'Der Klassiker: Das Postfach ist voll, jede Antwort kostet Formulierungsarbeit. Sprachmodelle '
       'sind stark darin, aus wenigen Stichpunkten einen sauberen, höflichen Antwortentwurf zu bauen. '
       'Du lieferst Anlass und Kernbotschaft, die KI liefert den Text, du prüfst und schickst ab.'),
 ('h3', 'So gehst du vor'),
 ('steps', [
  'Öffne dein KI-Tool (zum Beispiel ChatGPT, Copilot oder Claude).',
  'Beschreibe in zwei bis drei Sätzen, worum es geht und was die Antwort aussagen soll.',
  'Nenne Ton und Länge: freundlich-knapp, formell, ausführlich.',
  'Lies den Entwurf komplett, korrigiere Namen, Termine und Zusagen.',
  'Erst dann in das Mailprogramm kopieren und senden.']),
 ('ex', (
  'Schreibe eine kurze, freundliche Antwort auf eine Kundenmail. Anlass: Der Kunde fragt, ob sich '
  'der Liefertermin seiner Bestellung [KW 42] verschiebt. Kernbotschaft: Termin bleibt, '
  'wir melden uns einen Tag vorher noch einmal. Ton: professionell, warm, maximal 5 Sätze.',
  'Guten Tag [Name], vielen Dank für Ihre Nachfrage. Ihr Liefertermin in KW 42 bleibt wie '
  'vereinbart bestehen, daran ändert sich nichts. Wir melden uns einen Tag vorher noch einmal '
  'kurz bei Ihnen, damit Sie Bescheid wissen. Bei weiteren Fragen erreichen Sie uns jederzeit. '
  'Freundliche Grüße [Name]')),
 ('h3', 'Darauf achten'),
 ('ul', [
  'Keine Zusagen übernehmen, die du nicht geben willst: Die KI erfindet gern entgegenkommende Formulierungen.',
  'Interne Details (Preise, Konditionen, Vertragsdaten) nur einfügen, wenn dein Arbeitgeber das Tool freigegeben hat.',
  'Bei verärgerten Kunden: Entwurf als Rohtext nutzen, aber die Schlichtung selbst formulieren.']),
 ('tools', [('ChatGPT', 'https://chatgpt.com/'), ('Microsoft 365 Copilot', 'https://copilot.microsoft.com/'), ('Claude', 'https://claude.ai/')]),
]),
(2, 'Lesen & Verstehen', 'Lange Dokumente zusammenfassen', [
 ('p', 'Fachartikel, Studien, Richtlinien, Protokollberge: Vieles muss man nicht ganz lesen, sondern '
       'nur verstehen, was drinsteht. Sprachmodelle fassen lange Texte zuverlässig auf die Kernaussagen '
       'zusammen, wenn du sagst, für wen und wofür die Zusammenfassung gedacht ist.'),
 ('h3', 'So gehst du vor'),
 ('steps', [
  'Lade das Dokument ins Tool (PDF-Upload) oder füge den Text ein. Bei sehr langen Texten: abschnittsweise.',
  'Sage, was du brauchst: Entscheidungsvorlage, Überblick für Kollegen, Vorbereitung auf ein Meeting.',
  'Bitte um ein festes Format, zum Beispiel fünf Kernaussagen plus offene Fragen.',
  'Lass dir die Seitenzahlen oder Abschnitte nennen, aus denen die Aussagen stammen.',
  'Prüfe die zwei, drei wichtigsten Punkte im Original nach.']),
 ('ex', (
  'Fasse den folgenden Text für eine Teamleiterin zusammen, die in 5 Minuten entscheiden muss, '
  'ob das Dokument relevant für unser Projekt ist. Format: 1 Satz Gesamtfazit, dann 5 Stichpunkte '
  'mit den wichtigsten Aussagen, dann 3 offene Fragen, die das Dokument nicht beantwortet. '
  'Text: [Text einfügen]',
  'Fazit: Das Papier betrifft euer Projekt nur am Rand. Wichtigste Punkte: (1) Neue Frist ab '
  '[Datum] (2) Verantwortung wechselt an [Abteilung] (3) Budgetrahmen unverändert '
  '(4) Schulungspflicht für Nutzer (5) Nachweis quartalsweise. Offen: Auswirkungen auf '
  'Bestandssysteme, Kosten der Schulung, Übergangsregelung.')),
 ('h3', 'Darauf achten'),
 ('warn', '<b>Achtung bei Verträgen und rechtlichen Texten:</b> Eine KI-Zusammenfassung ersetzt keine '
          'Rechtsberatung. Sie hilft beim Verstehen und Sortieren, bindende Aussagen prüfst du im '
          'Originalwortlaut oder lässt sie prüfen.'),
 ('ul', [
  'Zahlen und Fristen immer im Original gegenlesen. Hier vertun sich Modelle am ehesten.',
  'Vertrauliche Dokumente nur in freigegebene Werkzeuge hochladen.']),
 ('tools', [('ChatGPT', 'https://chatgpt.com/'), ('Claude', 'https://claude.ai/'), ('Gemini', 'https://gemini.google.com/')]),
]),
(3, 'Meetings', 'Mitschnitt in Protokoll und Aufgaben verwandeln', [
 ('p', 'Viele Meeting- und KI-Tools erstellen heute automatisch eine Transkription. Der eigentliche '
       'Gewinn liegt im nächsten Schritt: Aus dem Rohtext wird ein lesbares Protokoll mit '
       'Entscheidungen und einer Aufgabenliste mit Verantwortlichen.'),
 ('h3', 'So gehst du vor'),
 ('steps', [
  'Transkript erzeugen (Meeting-Tool oder Diktierfunktion) und die Einwilligung aller Teilnehmenden einholen.',
  'Transkript ins Sprachmodell kopieren.',
  'Um festes Format bitten: Teilnehmende, Entscheidungen, Aufgaben mit Verantwortung und Frist, offene Punkte.',
  'Namen und Fristen im Transkript gegenprüfen, bevor das Protokoll rausgeht.']),
 ('ex', (
  'Hier ist das Transkript eines 30-minütigen Teammeetings: [Transkript]. Erstelle ein Protokoll mit: '
  '(1) Teilnehmende, (2) getroffene Entscheidungen als Stichpunkte, (3) Aufgaben als Tabelle mit den '
  'Spalten Aufgabe, Verantwortlich, Frist, (4) offene Fragen. Schreibe sachlich, ohne Umgangssprache.',
  'Entscheidungen: Relaunch-Termin auf den [15.] gelegt; Budget für Anzeigen um [Betrag] erhöht. '
  'Aufgaben: [A.]: Anzeigenmotiv bis [10.]; [B.]: Texte final bis [12.]; [C.]: Testplan bis [9.]. '
  'Offen: Wer übernimmt die Pressemitteilung?')),
 ('h3', 'Darauf achten'),
 ('ul', [
  'Mitschnitt und Transkript sind personenbezogene Daten: Einwilligung und firmeninterne Regeln klären.',
  'Aufgabenliste nie ungeprüft verschicken. Vertauschte Namen erzeugen echte Probleme.',
  'Ironie und Widerspruch im Meeting erkennt die KI oft nicht. Entscheidungen gegen den Wortlaut prüfen.']),
 ('tools', [('Microsoft 365 Copilot', 'https://copilot.microsoft.com/'), ('ChatGPT', 'https://chatgpt.com/')]),
]),
(4, 'Präsentieren', 'Aus Stichpunkten eine Präsentation bauen', [
 ('p', 'Die leere erste Folie ist der schwerste Schritt. Sprachmodelle bauen aus deinen Stichpunkten '
       'eine saubere Dramaturgie: Einstieg, Argumentation, Abschluss. Du bekommst eine Folienstruktur '
       'mit Titeln und Kernbotschaften, die du in deinem Tool nur noch gestaltest.'),
 ('h3', 'So gehst du vor'),
 ('steps', [
  'Sammle deine rohen Stichpunkte: Thema, Publikum, Ziel des Vortrags, Dauer.',
  'Bitte um eine Folienstruktur mit fester Folienzahl und je einer Kernbotschaft pro Folie.',
  'Lass dir zu jeder Folie Sprechernotizen geben.',
  'Übernimm die Struktur in PowerPoint, Keynote oder Google Slides und gestalte sie im Firmenlayout.',
  'Fakten, Zahlen und Beispiele aus eigenen, geprüften Quellen ergänzen.']),
 ('ex', (
  'Erstelle eine Folienstruktur für einen 10-minütigen Vortrag zum Thema [Thema] vor [Publikum: '
  'Geschäftsführung, wenig Technik-Hintergrund]. Ziel: Zustimmung zu [Entscheidung]. 8 Folien: '
  'Titel, Problem, Lösung, Nutzen, Kosten, Risiken, Zeitplan, nächster Schritt. Pro Folie: '
  'Titel, eine Kernbotschaft in einem Satz, 3 Stichpunkte, Sprechernotiz.',
  'Folie 3, Lösung: Kernbotschaft: Wir automatisieren den zeitraubendsten Schritt zuerst. Punkte: '
  'Pilot in [Team], Laufzeit 4 Wochen, Aufwand gering. Notiz: Betonen, dass kein Systemwechsel '
  'nötig ist, das senkt den wahrgenommenen Aufwand.')),
 ('h3', 'Darauf achten'),
 ('ul', [
  'Diagramme und Zahlen nie aus dem Modell übernehmen, sondern aus deinen echten Daten bauen.',
  'Firmenlayout und Bildrechte bleiben deine Aufgabe.',
  'Weniger ist mehr: Lass dir bewusst wenige Folien vorschlagen, sonst wird es eine Textwüste.']),
 ('tools', [('ChatGPT', 'https://chatgpt.com/'), ('Gemini', 'https://gemini.google.com/'), ('Microsoft 365 Copilot', 'https://copilot.microsoft.com/')]),
]),
(5, 'Tabellen & Daten', 'Formeln und Auswertungen bauen lassen', [
 ('p', 'SVERWEIS, INDEX, bedingte Formatierung, Pivot-Logik: Tabellenkalkulation ist mächtig, aber die '
       'Syntax sitzt selten. Sprachmodelle sind ausgesprochen gute Formel-Erklärer und -Bauer. Du '
       'beschreibst dein Tabellenlayout, die KI liefert die Formel und erklärt, was sie tut.'),
 ('h3', 'So gehst du vor'),
 ('steps', [
  'Beschreibe den Aufbau deiner Tabelle: welche Spalte enthält was, ab welcher Zeile.',
  'Formuliere das Ziel in einem Satz, zum Beispiel: Summe aller Umsätze pro Region, aber nur ab Juni.',
  'Lass dir die Formel für dein Programm geben (Excel und Google Sheets unterscheiden sich).',
  'Teste die Formel an wenigen Zeilen mit bekanntem Ergebnis, bevor du sie auf alles anwendest.',
  'Bitte bei Unklarheiten um eine schrittweise Erklärung der Formel.']),
 ('ex', (
  'Excel: In Spalte A stehen Datumswerte, in Spalte B Regionen, in Spalte C Umsätze (Daten ab Zeile 2). '
  'Ich brauche in Zelle F2 die Summe aller Umsätze der Region [Nord] aus dem Jahr [2026]. '
  'Erkläre die Formel danach in einfachen Worten.',
  '=SUMMEWENNS(C:C;B:B;"Nord";A:A;">=01.01.2026";A:A;"<=31.12.2026") – Die Formel summiert Spalte C, '
  'aber nur dort, wo in Spalte B Nord steht und das Datum in Spalte A im Jahr 2026 liegt. Hinweis: '
  'In Excel heißt die Funktion SUMMEWENNS (mit S am Ende); je nach Spracheinstellung mit Semikolon '
  'oder Komma trennen.')),
 ('h3', 'Darauf achten'),
 ('ul', [
  'Funktionsnamen und Trennzeichen hängen von Sprache und Programm ab. Immer im eigenen Programm testen.',
  'Bei sensiblen Firmenzahlen: Struktur beschreiben, echte Daten anonymisieren (Beispielwerte statt echter Kundendaten).',
  'Große Auswertungen in Teilschritte zerlegen und jeden Teilschritt prüfen.']),
 ('tools', [('ChatGPT', 'https://chatgpt.com/'), ('Microsoft 365 Copilot', 'https://copilot.microsoft.com/')]),
]),
(6, 'Recherche', 'Recherche mit Quellenangaben', [
 ('p', 'Klassische Suche liefert Trefferlisten, recherchierende KI-Tools liefern Antworten mit '
       'Quellenverweisen. Das spart das manuelle Öffnen von zehn Tabs. Wichtig ist der Unterschied: '
       'Ein reines Sprachmodell antwortet aus dem Trainingsstand, ein Recherche-Tool sucht live im Web '
       'und verlinkt seine Fundstellen.'),
 ('h3', 'So gehst du vor'),
 ('steps', [
  'Wähle ein Tool mit Live-Suche und Quellenlinks (zum Beispiel Perplexity oder die Suchfunktion in ChatGPT).',
  'Formuliere die Frage konkret: was genau, für welchen Zeitraum, für welche Region.',
  'Bitte ausdrücklich um Quellenangaben mit Link.',
  'Öffne die zwei, drei wichtigsten Quellen und prüfe, ob dort wirklich steht, was die Antwort behauptet.',
  'Für interne Notizen: Antwort samt Quellen speichern, mit Abrufdatum.']),
 ('ex', (
  'Welche Änderungen bringt die aktuelle Version von [Gesetz/Norm/Richtlinie] für kleine Unternehmen '
  'in Deutschland? Antworte auf Deutsch, nenne zu jeder Aussage die Quelle mit Link, und markiere '
  'ausdrücklich, wenn etwas umstritten oder noch nicht final ist.',
  'Beispielhafte Antwortstruktur: Punkt 1 mit Quelle [gesetzestext.de], Punkt 2 mit Quelle '
  '[Ministeriumsseite], dazu der Hinweis: Der Anwendungszeitpunkt ist noch Gegenstand des '
  'Verfahrens, Stand [Datum].')),
 ('h3', 'Darauf achten'),
 ('warn', '<b>Kernregel:</b> Eine Quellenangabe ist nur so gut wie ihr Inhalt. Modelle geben manchmal '
          'Links wieder, die zur Antwort passend klingen, aber etwas anderes sagen. Jede Zahl, die in '
          'deine Arbeit einfließt, einmal an der Quelle gegenlesen.'),
 ('ul', [
  'Aktualität prüfen: Manche Antworten mischen alte und neue Stände.',
  'Für verbindliche Auskünfte (Recht, Steuer, Medizin) gilt: KI-Recherche ist der Anfang, nicht der Beweis.']),
 ('tools', [('Perplexity', 'https://www.perplexity.ai/'), ('ChatGPT', 'https://chatgpt.com/'), ('Gemini', 'https://gemini.google.com/')]),
]),
(7, 'Schreiben', 'Ton und Stil eines Textes anpassen', [
 ('p', 'Derselbe Inhalt braucht je nach Empfänger einen anderen Ton: die interne Notiz, die Mail an '
       'die Geschäftsführung, der freundliche Hinweis an Kunden. Statt alles neu zu schreiben, '
       'lässt du dir einen bestehenden Text gezielt umschreiben.'),
 ('h3', 'So gehst du vor'),
 ('steps', [
  'Füge deinen Ausgangstext ein.',
  'Beschreibe Zielgruppe und gewünschte Wirkung: sachlich-formell, locker, wertschätzend, knapp.',
  'Setze Leitplanken: keine neuen Fakten, Länge beibehalten oder halbieren, Fachbegriffe erklären oder stehen lassen.',
  'Vergleiche Fassungen: Bitte um zwei Varianten, wenn du unsicher bist.',
  'Endredaktion von Hand: Deine Formulierungsmarke sollte erkennbar bleiben.']),
 ('ex', (
  'Schreibe die folgende Nachricht in zwei Varianten um: (1) formell für die Geschäftsführung, '
  '(2) freundlich und kurz für das Team. Regeln: keine neuen Fakten, keine Versprechen hinzufügen, '
  'Länge maximal 80 Wörter. Text: [Text einfügen]',
  'Variante 1: Zur Information: Der Termin für [Projekt] verschiebt sich auf [Datum]. Die Gründe '
  'sind [Grund]. Der angepasste Zeitplan liegt bei. Variante 2: Kurzes Update: [Projekt] startet '
  'erst am [Datum], weil [Grund]. Neuer Plan hängt an, Fragen gern direkt an mich.')),
 ('h3', 'Darauf achten'),
 ('ul', [
  'Nein sagen zu neuen Inhalten: Ohne Leitplanken ergänzt das Modell gern schmeichelnde Floskeln oder Zusagen.',
  'Bei heiklen Texten (Kritik, Kündigung von Verträgen, HR-Themen) die KI nur für Alternativformulierungen nutzen.',
  'Firmen-Ton: Wenn es einen Styleguide gibt, die wichtigsten Regeln in den Prompt kopieren.']),
 ('tools', [('ChatGPT', 'https://chatgpt.com/'), ('Claude', 'https://claude.ai/'), ('DeepL Write', 'https://www.deepl.com/translator')]),
]),
(8, 'Content', 'Aus einem Inhalt viele Formate machen', [
 ('p', 'Ein guter Inhalt kann mehrfach arbeiten: Der Fachartikel wird zur Newsletter-Sektion, zum '
       'Social-Post, zur Kurzfassung für die Intranet-Startseite. Diese Umarbeitung ist '
       'Fleißarbeit, und genau die übernimmt das Modell schnell und gleichbleibend gut.'),
 ('h3', 'So gehst du vor'),
 ('steps', [
  'Lege den Quelltext bereit, zum Beispiel deinen fertigen Artikel oder die Pressemitteilung.',
  'Liste die Zielformate mit Rahmenbedingungen: Länge, Ton, Zielgruppe, Kanal.',
  'Lass jedes Format einzeln erzeugen, mit Verweis auf den Quelltext.',
  'Prüfe jedes Format auf Aussagegenauigkeit: Kürzungen verändern gern die Aussage.',
  'Hashtags, Links und Verweise ergänzt du manuell aus deinen echten Assets.']),
 ('ex', (
  'Hier ist ein Artikel: [Text]. Erstelle daraus: (1) eine Newsletter-Einleitung mit maximal '
  '40 Wörtern, die neugierig macht, (2) einen Social-Post für ein berufliches Netzwerk, '
  'sachlich, 3 Sätze, (3) drei alternative Überschriften. Keine erfundenen Zahlen oder Zitate.',
  '(1) [Thema] klingt trocken, betrifft aber fast jedes Team: [Kernaussage in einem Satz]. '
  '(2) Neu auf dem Blog: [Kernaussage]. Warum das für [Zielgruppe] relevant ist, steht hier: [Link]. '
  '(3) Überschriften: [Variante A / B / C].')),
 ('h3', 'Darauf achten'),
 ('ul', [
  'Kanalregeln (Zeichenlimits, Tonalität) explizit nennen, sonst wird alles generisch.',
  'Zahlen und Zitate aus dem Quelltext wörtlich übernehmen oder streichen, nie uminterpretieren.',
  'Wiedererkennung: Ein gemeinsames Kernstatement pro Kampagne vorgeben.']),
 ('tools', [('ChatGPT', 'https://chatgpt.com/'), ('Claude', 'https://claude.ai/')]),
]),
(9, 'Automatisieren', 'Kleine Automatisierungen ohne Programmierkenntnisse', [
 ('p', 'Dateien umbenennen, Tabellen zusammenführen, Ordner aufräumen: Viele wiederkehrende '
       'Handgriffe ließen sich mit einem kleinen Skript erledigen. Du musst dafür nicht '
       'programmieren können, aber du musst beschreiben können, was passieren soll. Das Modell '
       'schreibt das Skript, du testest es an Kopien deiner Daten.'),
 ('h3', 'So gehst du vor'),
 ('steps', [
  'Beschreibe die Aufgabe wie für eine Kollegin: Ausgangslage, gewünschtes Ergebnis, Ausnahmen.',
  'Nenne deine Umgebung: Windows oder Mac, Excel oder Google Sheets, welche Ordnerstruktur.',
  'Bitte um ein Skript mit Kommentaren und einer kurzen Anleitung zum Ausführen.',
  'Teste immer zuerst an einer Kopie, nie an Originaldaten.',
  'Wenn etwas schiefgeht: Fehlermeldung komplett zurück ins Modell kopieren und korrigieren lassen.']),
 ('ex', (
  'Schreibe ein kleines Python-Skript: In einem Ordner liegen PDF-Dateien mit Namen wie '
  '"scan 001.pdf". Das Skript soll alle Dateien nach dem Muster [YYYY-MM-TT]_[fortlaufende '
  'Nummer].pdf umbenennen, das Datum aus dem Dateidatum nehmen und vorher eine Vorschau der '
  'Änderungen zeigen, ohne schon etwas umzubenennen. Erkläre, wie ich es unter Windows ausführe.',
  'Das Modell liefert ein kommentiertes Skript mit einem Vorschau-Modus (erst anzeigen, dann '
  'umbenennen) und einer Schritt-für-Schritt-Anleitung: Python installieren, Skript speichern, '
  'im Ordner ausführen, Vorschau prüfen, dann mit echtem Lauf umbenennen.')),
 ('h3', 'Darauf achten'),
 ('warn', '<b>Sicherheitsregel:</b> Führe nur Skripte aus, deren Schritte du grob nachvollziehen '
          'kannst. Lass dir jede Zeile erklären, wenn du unsicher bist. Skripte aus dem Netz oder '
          'aus dem Modell nie ungeprüft auf Firmendaten loslassen.'),
 ('ul', [
  'Backups und Testkopien sind Pflicht, kein Bonus.',
  'Für dauerhafte Firmenprozesse gehört die Automatisierung in die IT-Abteilung, nicht in die Privatskripte.']),
 ('tools', [('ChatGPT', 'https://chatgpt.com/'), ('Claude', 'https://claude.ai/')]),
]),
(10, 'Sprachen', 'Übersetzen und fremdsprachige Mails meistern', [
 ('p', 'KI-Übersetzer liefern heute idiomatische Ergebnisse statt Wort-für-Wort-Konstrukte. '
       'Im Arbeitsalltag geht es oft um mehr als Übersetzung: die richtige Anrede, die passende '
       'Höflichkeitsform, kulturelle Nuancen in Geschäftsmails.'),
 ('h3', 'So gehst du vor'),
 ('steps', [
  'Für reine Übersetzung: Text in ein Übersetzungstool wie DeepL geben, Sprachvariante wählen (zum Beispiel britisches oder amerikanisches Englisch).',
  'Für Geschäftsmails zusätzlich den Kontext nennen: Wer schreibt an wen, wie gut kennt man sich, wie formell.',
  'Alternativen anfordern: formell und weniger formell, dann mischen.',
  'Fachbegriffe vorab als Glossar mitgeben, damit sie konsistent bleiben.',
  'Wichtige Mails von jemandem mit Sprachkenntnissen gegenlesen lassen.']),
 ('ex', (
  'Übersetze die folgende deutsche Mail ins Englische für einen neuen Geschäftskontakt in '
  'Großbritannien. Ton: höflich und professionell, nicht steif. Behalte die Struktur. '
  'Fachbegriffe: [Begriff] = [englischer Begriff]. Mail: [Text einfügen]',
  'Dear [Name], Thank you for your message. The delivery date in week 42 remains unchanged, '
  'and we will confirm again the day before. Please do not hesitate to get in touch if you '
  'have any questions. Kind regards, [Name]')),
 ('h3', 'Darauf achten'),
 ('ul', [
  'Anrede und Höflichkeitsstufen sind kulturabhängig. Im Zweifel eine Stufe formeller wählen.',
  'Vertrags- und Rechtstexte gehören in beglaubigte Übersetzung, nicht ins KI-Tool.',
  'Idiome und Wortspiele übertragen Modelle oft wörtlich. Stolperstellen selbst markieren lassen.']),
 ('tools', [('DeepL', 'https://www.deepl.com/translator'), ('ChatGPT', 'https://chatgpt.com/'), ('Claude', 'https://claude.ai/')]),
]),
(11, 'Wissen', 'Eigene Dokumente befragen', [
 ('p', 'Wo war noch mal die Folie mit den Zahlen vom Frühjahr? Was steht in der alten '
       'Projektdoku zum Thema Wartung? Statt Ordner zu durchsuchen, lädst du die relevanten '
       'Dokumente in ein KI-Tool mit Datei-Upload und stellst Fragen dazu. Die Antwort kommt '
       'mit Fundstelle, und du springst direkt an die richtige Stelle.'),
 ('h3', 'So gehst du vor'),
 ('steps', [
  'Lege die einschlägigen Dokumente zusammen: die Projektdoku, das Protokoll, die Tabelle.',
  'Lade sie ins Tool (Projektfunktion oder Datei-Upload) und frage in ganzen Sätzen.',
  'Bitte um Nennung der Fundstelle: Dokument, Abschnitt, Seitenzahl.',
  'Schlage die Stelle im Original nach, bevor du die Antwort weiterverwendest.',
  'Halte die Dokumentensammlung klein und aktuell: zehn passende Dokumente schlagen hundert ungeordnete.']),
 ('ex', (
  'Ich habe dir drei Dokumente hochgeladen: [Projektdoku 2025], [Wartungsvertrag], '
  '[Protokoll März]. Frage: Welche Wartungsintervalle sind vereinbart und wer trägt die Kosten '
  'für Ersatzteile? Antworte kurz und nenne zu jeder Aussage das Dokument und den Abschnitt.',
  'Intervall: halbjährlich, laut [Wartungsvertrag], Abschnitt [3.2]. Ersatzteile: trägt der '
  'Auftraggeber, Ausnahme Verschleißteile, Abschnitt [5.1]. Hinweis: Im Protokoll März wurde '
  'ein zusätzlicher Termin vereinbart, der nicht im Vertrag steht.')),
 ('h3', 'Darauf achten'),
 ('warn', '<b>Vertraulichkeit zuerst:</b> Diese Nutzung ist nur erlaubt, wenn dein Arbeitgeber das '
          'Tool und den Upload freigegeben hat. Viele Anbieter stellen dafür Business-Konten mit '
          'eigenen Datenschutzvereinbarungen. Private Konten sind dafür nicht gedacht.'),
 ('ul', [
  'Widersprüche zwischen Dokumenten weist das Modell nicht immer aus. Sie in der Frage gezielt adressieren.',
  'Fundstellen-Angaben können ungenau sein. Kurz nachschlagen kostet Sekunden und schützt vor Fehlern.']),
 ('tools', [('ChatGPT', 'https://chatgpt.com/'), ('Claude', 'https://claude.ai/'), ('Microsoft 365 Copilot', 'https://copilot.microsoft.com/')]),
]),
(12, 'Weiterbildung', 'Lernplan und Sparring für neue Themen', [
 ('p', 'Neue Software, neue Regelungen, ein neues Aufgabenfeld: Berufliches Lernen scheitert selten '
       'am Material, sondern an der Struktur. Ein Sprachmodell baut dir einen Lernplan mit deinem '
       'Zeitbudget und spielt danach den Sparringspartner: Es erklärt, fragt ab und gibt Feedback.'),
 ('h3', 'So gehst du vor'),
 ('steps', [
  'Beschreibe Ausgangslage und Ziel: Was kannst du schon, was willst du wann können?',
  'Nenne dein Zeitbudget, zum Beispiel dreimal pro Woche 30 Minuten.',
  'Lass dir einen Wochenplan mit kleinen Einheiten geben.',
  'Nutze dieselbe Unterhaltung als Tutor: Erkläre mir das Konzept, stelle mir drei Verständnisfragen, korrigiere meine Antworten.',
  'Für das eigentliche Lernmaterial (Kurse, Dokumentation, Fachartikel) frag nach konkreten Quellen und prüfe sie.']),
 ('ex', (
  'Ich bin [Rolle] und möchte in 6 Wochen [Thema] so weit lernen, dass ich [konkretes Ziel] '
  'selbstständig kann. Ich kann montags, mittwochs und freitags je 30 Minuten investieren. '
  'Erstelle einen Wochenplan mit konkreten Lerneinheiten und einem kurzen Selbsttest am Ende '
  'jeder Woche. Danach: Stelle mir die drei Fragen aus Woche 1 und warte auf meine Antworten.',
  'Woche 1: Grundlagen [Thema], Einheit 1: Begriffe und Zusammenhänge (30 Min), Einheit 2: '
  'erste Übung [Beispiel], Einheit 3: Wiederholung plus Selbsttest. Selbsttest: 3 Fragen, '
  'die du mir hier beantwortest, ich gebe dir Feedback.')),
 ('h3', 'Darauf achten'),
 ('ul', [
  'Lernpläne sind nur so gut wie dein Durchhaltevermögen: lieber kleine Einheiten fest einplanen.',
  'Prüfungsrelevante Inhalte (Zertifikate, Compliance) immer gegen die offiziellen Lehrmaterialien abgleichen.',
  'Das Modell als Tutor lobt viel. Bitte ausdrücklich um ehrliches, direktes Feedback.']),
 ('tools', [('ChatGPT', 'https://chatgpt.com/'), ('Gemini', 'https://gemini.google.com/'), ('Claude', 'https://claude.ai/')]),
]),
]

SOURCES_PAGE = '''
<h2>Quellen & Werkzeuge</h2>
<p>In diesem Guide kommen folgende Werkzeuge vor. Die Nennung ist keine Empfehlung im rechtlichen
Sinn und keine Werbung; welche Tools du im Job nutzen darfst, entscheidet dein Arbeitgeber.
Alle Angaben ohne Gewähr, maßgeblich sind die Anbieterseiten.</p>
<table>
<thead><tr><th>Werkzeug</th><th>Anbieter / Seite</th><th>Typische Stärke im Büroalltag</th></tr></thead>
<tbody>
<tr><td>ChatGPT</td><td><a href="https://chatgpt.com/">chatgpt.com</a> (OpenAI, <a href="https://openai.com/">openai.com</a>)</td><td>Allrounder: Texte, Struktur, Skripte, Datei-Uploads</td></tr>
<tr><td>Microsoft 365 Copilot</td><td><a href="https://copilot.microsoft.com/">copilot.microsoft.com</a> (Microsoft)</td><td>Integration in Outlook, Word, Excel, Teams</td></tr>
<tr><td>Claude</td><td><a href="https://claude.ai/">claude.ai</a> (Anthropic, <a href="https://www.anthropic.com/">anthropic.com</a>)</td><td>Lange Dokumente, sorgfältige Textarbeit</td></tr>
<tr><td>Gemini</td><td><a href="https://gemini.google.com/">gemini.google.com</a> (Google)</td><td>Recherche und Arbeit nahe am Google-Ökosystem</td></tr>
<tr><td>Perplexity</td><td><a href="https://www.perplexity.ai/">perplexity.ai</a></td><td>Recherche mit direkt verlinkten Quellen</td></tr>
<tr><td>DeepL</td><td><a href="https://www.deepl.com/translator">deepl.com/translator</a></td><td>Idiomatische Übersetzungen und Stilvarianten</td></tr>
</tbody></table>
<h3>So liest du die Beispiele in diesem Guide</h3>
<p>Alle Beispiel-Dialoge sind redaktionell erstellte Muster. Sie zeigen Aufbau und Formulierung eines
guten Prompts und einer typischen Antwort; sie sind keine Screenshots oder Protokolle echter
Unterhaltungen. Platzhalter in [eckigen Klammern] ersetzt du durch deine Angaben.</p>
<div class="note"><b>Rechtlicher Hinweis:</b> Dieser Guide ersetzt keine Rechts-, Steuer- oder
Datenschutzberatung. Für die Freigabe von KI-Werkzeugen im Betrieb sind die Richtlinien deines
Arbeitgebers und gegebenenfalls die Datenschutzbeauftragte zuständig.</div>
'''
