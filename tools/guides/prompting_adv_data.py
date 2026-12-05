# Prompting für Fortgeschrittene: Muster, Fehler, Prüfroutinen – Seiteninhalte.
# page = (kicker, titel, lead, blocks)
PAGES = [
("Start", "Für wen ist dieser Guide?", "Du nutzt Chatbots schon. Jetzt geht es um verlässlich gute Ergebnisse.", [
 ('p', "Dieser Guide richtet sich an Menschen, die ChatGPT, Gemini, Claude oder ähnliche Werkzeuge bereits regelmäßig nutzen und merken: Mal klappt es hervorragend, mal kommt Murks. Das Ziel ist nicht, magische Zauberformeln zu sammeln, sondern drei Dinge zu lernen: bewährte <b>Muster</b> für Aufträge, typische <b>Fehler</b> samt Gegenmitteln und kurze <b>Prüfroutinen</b>, mit denen du Antworten kontrollierst, bevor du sie benutzt."),
 ('p', "Alle Empfehlungen stützen sich auf die öffentlich dokumentierten Hinweise der Modellanbieter und auf veröffentlichte Forschung (Quellenliste am Ende). Wo eine Aussage nur Erfahrung oder Faustregel ist, steht das dabei. Konkrete Zahlen zu Trefferquoten nennen wir nicht, weil sie von Modell, Aufgabe und Version abhängen."),
 ('merk', "<b>Merksatz:</b> Ein guter Prompt ist ein klarer Arbeitsauftrag. Eine gute Routine ist das, was danach kommt: prüfen."),
 ('h3', "So liest du den Guide"),
 ('ul', ["<b>Kapitel 1 (Muster):</b> sechs Bausteine, die du kombinieren kannst.", "<b>Kapitel 2 (Fehler):</b> acht typische Stolperfallen mit Gegenmittel.", "<b>Kapitel 3 (Prüfroutinen):</b> Checklisten, die du in zwei Minuten abarbeitest.", "<b>Anhang:</b> Vorlagen zum Kopieren, Glossar, Quellen."]),
 ('note', "In Beispielen ersetzt du alles in [eckigen Klammern] durch deine Angaben. Die Beispiele sind Vorschläge zum Ausprobieren, keine garantierten Rezepte."),
]),

("Kapitel 1 · Muster", "Muster 1: Rolle, Ziel, Rahmen", "Der Grundaufbau, auf dem alles andere ruht.", [
 ('p', "Die Dokumentationen von OpenAI, Anthropic und Google empfehlen übereinstimmend, Aufgaben klar und direkt zu beschreiben und Kontext mitzugeben. Ein praktischer Aufbau mit drei Teilen:"),
 ('table', ["Baustein|Frage|Beispiel", "Rolle|Aus welcher Sicht soll geantwortet werden?|Du bist Lektorin für Sachtexte.", "Ziel|Was soll am Ende vorliegen?|Kürze den Text auf 120 Wörter, ohne Fakten zu ändern.", "Rahmen|Welche Grenzen gelten?|Du-Ansprache, keine Fachbegriffe, nichts hinzuerfinden."]),
 ('h3', "Beispiel-Prompt"),
 ('pre', "Rolle: Du bist Lektor für Sachtexte.\nZiel: Kürze den folgenden Text auf maximal 120 Wörter.\nRahmen: Behalte alle Zahlen und Namen, erfinde nichts dazu,\nschreibe in der Du-Form.\nText: [TEXT]"),
 ('merk', "<b>Merksatz:</b> Was du nicht sagst, entscheidet das Modell für dich. Sag es lieber selbst."),
 ('warn', "Eine Rolle ersetzt keine Fachkenntnis. „Du bist Arzt“ macht Antworten nicht medizinisch verlässlich. Bei Gesundheit, Recht und Geld bleibt die Prüfung durch echte Quellen Pflicht."),
]),

("Kapitel 1 · Muster", "Muster 2: Beispiele statt Beschreibungen", "Few-Shot: zeigen, was du meinst.", [
 ('p', "Manchmal ist ein Wunschformat schwer zu beschreiben, aber leicht zu zeigen. Dann gibst du dem Modell ein bis drei Beispiele für Eingabe und gewünschte Ausgabe. In der Forschung heißt das „Few-Shot Prompting“. Das GPT-3-Paper von OpenAI (Brown et al., 2020) beschreibt, dass große Sprachmodelle Aufgaben allein aus wenigen Beispielen im Prompt erledigen können, ohne zusätzliches Training."),
 ('h3', "Beispiel: Stichpunkte in Betreffzeilen verwandeln"),
 ('pre', "Wandle Stichpunkte in eine E-Mail-Betreffzeile um (max. 6 Wörter).\n\nStichpunkte: Termin verschoben, neuer Termin Dienstag 10 Uhr\nBetreff: Neuer Termin: Dienstag, 10 Uhr\n\nStichpunkte: Rechnung fehlt, bitte nachsenden\nBetreff: Rechnung fehlt, bitte nachsenden\n\nStichpunkte: [DEINE STICHPUNKTE]\nBetreff:"),
 ('ul', ["<b>Wähle Beispiele, die dem echten Fall ähneln.</b> Das Modell übernimmt Muster, auch zufällige.", "<b>Zeige Varianz:</b> Wenn alle Beispiele gleich lang sind, werden die Antworten gleich lang.", "<b>Trenne Beispiele klar</b> von der eigentlichen Aufgabe, etwa durch Leerzeilen oder Markierungen."]),
 ('merk', "<b>Merksatz:</b> Ein gutes Beispiel ersetzt einen langen Absatz Erklärung."),
]),

("Kapitel 1 · Muster", "Muster 3: Schritt für Schritt denken lassen", "Bei Rechen- und Logikaufgaben oft hilfreich.", [
 ('p', "Die Studie „Chain-of-Thought Prompting Elicits Reasoning in Large Language Models“ (Wei et al., 2022) zeigt: Wenn Beispiele Zwischenschritte enthalten, lösen große Modelle mehrstufige Denkaufgaben besser als ohne. In der Praxis hilft oft schon die Bitte, Annahmen und Rechenschritte offen zu zeigen."),
 ('pre', "Löse die Aufgabe in nummerierten Schritten.\nNenne zuerst deine Annahmen.\nGib am Ende das Ergebnis in einer eigenen Zeile an.\nAufgabe: [AUFGABE]"),
 ('h3', "Wozu das gut ist"),
 ('ul', ["Du siehst, <b>wo</b> eine Rechnung kippt, und kannst gezielt nachfragen.", "Falsche Annahmen werden sichtbar, bevor sie im Ergebnis stecken.", "Neuere „Reasoning“-Modelle denken teils von sich aus in Schritten. Prüfe in der Dokumentation deines Werkzeugs, ob zusätzliche Schritt-Anweisungen dort empfohlen werden."]),
 ('warn', "Sichtbare Schritte sind keine Garantie. Auch eine schön begründete Rechnung kann falsch sein. Rechne Zahlen bei wichtigen Themen selbst nach."),
 ('merk', "<b>Merksatz:</b> Zwischenschritte machen Fehler sichtbar. Sie machen sie nicht unmöglich."),
]),

("Kapitel 1 · Muster", "Muster 4: Format und Struktur vorgeben", "Damit du Antworten weiterverwenden kannst.", [
 ('p', "Wer das Ausgabeformat nennt, bekommt Antworten, die sich ohne Nacharbeit weiterverwenden lassen. Die Anbieter-Dokumentationen empfehlen ausdrücklich, das gewünschte Format zu beschreiben oder per Beispiel vorzugeben."),
 ('table', ["Wunsch|Formulierung", "Vergleich|Stelle die Optionen in einer Tabelle mit den Spalten [A], [B], [C] gegenüber.", "Weiterverarbeitung|Antworte ausschließlich als Liste mit einem Eintrag pro Zeile, ohne Einleitung.", "Lange Texte|Gliedere in Überschriften und je maximal 3 Sätze pro Abschnitt.", "Entscheidung|Beginne mit einer Empfehlung in einem Satz, danach die Begründung in 3 Stichpunkten."]),
 ('h3', "Trenner nutzen"),
 ('p', "Wenn dein Prompt Anweisungen und eigenen Text mischt (E-Mail, Artikel, Tabelle), grenze den Text sichtbar ab, etwa mit Markierungen wie ---TEXT BEGINN--- und ---TEXT ENDE---. So verwechselt das Modell Anweisung und Material seltener. Das ist auch eine Schutzmaßnahme: Fremdtexte können selbst Befehle enthalten, die das Modell nicht befolgen soll."),
 ('merk', "<b>Merksatz:</b> Sag, wie die Antwort aussehen soll, bevor sie geschrieben wird."),
]),

("Kapitel 1 · Muster", "Muster 5: Erst fragen lassen", "Fehlende Angaben holen, bevor geraten wird.", [
 ('p', "Viele schlechte Antworten entstehen, weil dem Modell Informationen fehlen und es einfach Annahmen trifft. Du kannst diese Lücke schließen, indem du das Modell nachfragen lässt."),
 ('pre', "Ich möchte [ZIEL]. Stelle mir zuerst bis zu 5 Fragen, die du\nfür ein gutes Ergebnis brauchst. Warte auf meine Antworten.\nErst danach beginnst du mit der Aufgabe."),
 ('h3', "Wann das besonders hilft"),
 ('ul', ["Pläne und Entscheidungen, die von deiner Lage abhängen (Reise, Lernplan, Budget).", "Texte für ein bestimmtes Publikum, das du dem Modell erst beschreiben musst.", "Alles, wo du selbst noch nicht genau weißt, was du willst."]),
 ('h3', "Gegenstück: Unsicherheit zulassen"),
 ('pre', "Wenn dir für eine Antwort Informationen fehlen oder du dir nicht\nsicher bist, sag das ausdrücklich, statt etwas zu vermuten."),
 ('note', "Diese Formulierung wird in den Prompt-Hinweisen der Anbieter in ähnlicher Form empfohlen, damit Modelle weniger raten. Sie senkt das Risiko erfundener Angaben, schließt es aber nicht aus."),
 ('merk', "<b>Merksatz:</b> Ein Modell, das nachfragen darf, rät weniger."),
]),

("Kapitel 1 · Muster", "Muster 6: Aufgaben zerlegen und verketten", "Große Aufträge in kleine, prüfbare Schritte teilen.", [
 ('p', "Ein einziger Mega-Prompt („Schreibe meine ganze Bewerbung, plane den Umzug und optimiere meinen Lebenslauf“) liefert selten gute Ergebnisse. Besser: eine Kette aus kleinen Aufträgen, bei der du nach jedem Schritt kurz prüfst. Auch Anthropic und OpenAI empfehlen in ihren Leitfäden, komplexe Aufgaben in Teilaufgaben zu zerlegen."),
 ('steps', ["<b>Sammeln:</b> „Liste alle Anforderungen aus dieser Stellenanzeige auf.“", "<b>Abgleichen:</b> „Welche davon deckt mein Lebenslauf ab, welche nicht? Tabelle.“", "<b>Entwerfen:</b> „Schreibe nur den zweiten Absatz des Anschreibens, der die Lücken ehrlich adressiert.“", "<b>Prüfen:</b> „Markiere jede Aussage, die nicht in meinem Lebenslauf steht.“"]),
 ('h3', "Vorteile"),
 ('ul', ["Fehler fallen früh auf, nicht erst am Ende.", "Du behältst die Kontrolle über Inhalt und Richtung.", "Zwischenergebnisse kannst du speichern und wiederverwenden."]),
 ('merk', "<b>Merksatz:</b> Kleine Schritte, kurze Kontrolle, dann der nächste Schritt."),
]),
]

PAGES += [
("Kapitel 2 · Fehler", "Fehler 1 bis 3: Zu vage, zu viel, zu widersprüchlich", "Die häufigsten Ursachen für enttäuschende Antworten.", [
 ('h3', "Fehler 1: Der vage Auftrag"),
 ('p', "„Schreib was über Kaffee“ lässt alles offen: Länge, Ton, Publikum, Zweck. Das Modell füllt die Lücken mit dem Durchschnitt."),
 ('table', ["Schwach|Besser", "Hilf mir bei meiner Bewerbung.|Prüfe mein Anschreiben für eine Stelle als [BERUF] auf Klarheit und kürze es auf eine Seite. Ton: sachlich, freundlich.", "Erkläre Aktien.|Erkläre Aktien in 5 Sätzen für Einsteiger ohne Vorwissen, mit einem Alltagsvergleich."]),
 ('h3', "Fehler 2: Alles in einen Prompt"),
 ('p', "Sieben Aufgaben auf einmal führen dazu, dass einzelne zu kurz kommen. Gegenmittel: Muster 6 (Aufgaben verketten)."),
 ('h3', "Fehler 3: Widersprüchliche Anweisungen"),
 ('p', "„Fasse dich kurz, aber erkläre jedes Detail“ lässt das Modell raten, was Vorrang hat. Gib bei Konflikten eine Rangfolge an: „Kürze hat Vorrang vor Vollständigkeit.“"),
 ('merk', "<b>Merksatz:</b> Ein Auftrag, ein Ziel, eine Rangfolge."),
]),

("Kapitel 2 · Fehler", "Fehler 4 und 5: Fehlender Kontext, falsche Reihenfolge", "Das Modell kennt weder dich noch dein Material.", [
 ('h3', "Fehler 4: Das Modell weiß nicht, was du weißt"),
 ('p', "Ein Chatbot kennt dein Projekt, deine Firma und deine Vorlieben nicht, außer du sagst sie ihm oder das Werkzeug speichert sie in einer Gedächtnisfunktion. Gib Kontext: Wer liest das? Was ist der Zweck? Was gibt es schon?"),
 ('h3', "Fehler 5: Wichtiges geht im langen Text unter"),
 ('p', "Die Studie „Lost in the Middle“ (Liu et al., 2023) fand bei den untersuchten Modellen: Die Leistung war am besten, wenn relevante Informationen am Anfang oder Ende eines langen Kontexts standen, und sank, wenn sie in der Mitte lagen. Ob und wie stark das für ein aktuelles Modell gilt, kann sich unterscheiden."),
 ('ul', ["Setze die <b>Aufgabe und wichtige Regeln</b> an den Anfang und, bei sehr langem Material, wiederhole sie am Ende.", "Gib nur das Material mit, das für die Aufgabe nötig ist.", "Bei langen Dokumenten: Lass erst die relevanten Abschnitte heraussuchen, dann damit arbeiten."]),
 ('note', "Hinweis: Das ist eine Vorsichtsregel aus Forschungsergebnissen, kein Naturgesetz. Teste mit deinem Werkzeug, ob die Reihenfolge einen Unterschied macht."),
 ('merk', "<b>Merksatz:</b> Gib genug Kontext, aber nicht den ganzen Keller."),
]),

("Kapitel 2 · Fehler", "Fehler 6: Erfundene Fakten und Quellen", "Halluzinationen erkennen und eindämmen.", [
 ('p', "Sprachmodelle erzeugen Text, der plausibel klingt. Das schließt erfundene Zahlen, Zitate, Studien und Links ein. Anbieter weisen in ihrer Dokumentation selbst darauf hin, dass Ausgaben fehlerhaft sein können."),
 ('h3', "Gegenmittel"),
 ('ul', ["<b>Material mitgeben:</b> „Antworte nur auf Basis des folgenden Textes. Steht die Antwort dort nicht, schreibe: nicht im Text.“", "<b>Belegstelle verlangen:</b> „Zitiere zu jeder Aussage die passende Stelle aus dem Text.“", "<b>Links selbst öffnen:</b> Existiert die Quelle? Steht dort wirklich, was behauptet wird?", "<b>Suchfunktion nutzen,</b> wenn dein Werkzeug eine hat, und trotzdem die Quellen prüfen."]),
 ('warn', "Nenne einem Modell nie einfach „Quellen“ als Beweis. Erfundene Quellenangaben sehen echten zum Verwechseln ähnlich. Verlass dich nur auf Quellen, die du selbst geöffnet hast."),
 ('merk', "<b>Merksatz:</b> Kein Beleg, den du nicht selbst geöffnet hast, zählt als Beleg."),
]),

("Kapitel 2 · Fehler", "Fehler 7 und 8: Zu schnell zufrieden, zu leichtgläubig", "Die menschlichen Fallen.", [
 ('h3', "Fehler 7: Die erste Antwort ist die letzte"),
 ('p', "Die erste Antwort ist ein Entwurf. Gib Rückmeldung wie bei einem Mitarbeiter: „Absatz 2 ist zu abstrakt, bring ein konkretes Beispiel“ funktioniert besser als „Mach es besser“. Beschreibe, was gut war, damit es erhalten bleibt."),
 ('h3', "Fehler 8: Selbstsicherer Ton wird mit Richtigkeit verwechselt"),
 ('p', "Ein Modell klingt in der Regel gleich überzeugt, ob richtig oder falsch. Die Sprache sagt nichts darüber, wie sicher die Aussage ist. Auch freundliches Zustimmen („Gute Frage! Du hast recht“) ist kein Beleg. Frag gezielt nach Gegenargumenten."),
 ('pre', "Nenne 3 starke Argumente, die gegen meine Annahme sprechen.\nWas müsste wahr sein, damit meine Annahme falsch ist?"),
 ('h3', "Eine Datenschutz-Erinnerung"),
 ('p', "Gib keine Passwörter, Zugangsdaten, Gesundheits- oder Kundendaten in Chatbots ein, solange du nicht geprüft hast, wie dein Anbieter Eingaben speichert und verwendet. Die Datenschutzhinweise des jeweiligen Anbieters sind dafür maßgeblich."),
 ('merk', "<b>Merksatz:</b> Überzeugend klingen ist nicht dasselbe wie stimmen."),
]),

("Kapitel 3 · Prüfroutinen", "Die Zwei-Minuten-Prüfung", "Eine Checkliste, bevor du eine Antwort benutzt.", [
 ('p', "Je wichtiger die Verwendung, desto gründlicher die Prüfung. Diese fünf Fragen dauern zwei Minuten und fangen die meisten Probleme:"),
 ('steps', ["<b>Aufgabe erfüllt?</b> Beantwortet der Text genau die Frage, die du gestellt hast, im gewünschten Format und in der gewünschten Länge?", "<b>Zahlen und Namen:</b> Stimmen alle Zahlen, Daten, Namen und Schreibweisen mit deiner Vorlage oder einer echten Quelle überein?", "<b>Quellen:</b> Hast du jeden genannten Link selbst geöffnet? Steht dort wirklich, was behauptet wird?", "<b>Erfundenes:</b> Gibt es Aussagen, die zu glatt oder zu genau wirken, etwa ein Zitat, eine Studie, eine Funktion, die du nicht kennst?", "<b>Folgen:</b> Was passiert, wenn das falsch ist? Wenn es wehtut (Geld, Gesundheit, Recht, Ruf), prüfe doppelt oder frag eine Fachperson."]),
 ('table', ["Einsatz|Mindestprüfung", "Brainstorming, Ideen|Frage 1 reicht", "E-Mail, Text nach außen|Fragen 1, 2 und 4", "Fakten, Zahlen, Zitate|alle fünf, Quellen selbst öffnen", "Gesundheit, Recht, Geld|alle fünf plus Fachperson oder offizielle Stelle"]),
 ('note', "Die Zuordnung ist eine Faustregel dieses Guides, kein Standard."),
 ('merk', "<b>Merksatz:</b> Prüftiefe richtet sich nach dem Schaden, den ein Fehler anrichten kann."),
]),

("Kapitel 3 · Prüfroutinen", "Das Modell sich selbst prüfen lassen, richtig eingesetzt", "Nützlich als zweite Meinung, nie als einziger Beleg.", [
 ('p', "Du kannst ein Modell bitten, eine eigene oder fremde Antwort zu kritisieren. Das findet oft Lücken, Widersprüche und unklare Stellen. Es ersetzt aber keine Prüfung gegen eine unabhängige Quelle, weil das Modell dieselben Wissenslücken hat wie beim ersten Mal."),
 ('h3', "Drei brauchbare Prüf-Prompts"),
 ('pre', "1. Lies deine Antwort noch einmal. Liste alle Aussagen auf,\n   die auf Fakten beruhen, und markiere, wie sicher du bist\n   (sicher, wahrscheinlich, geraten).\n\n2. Suche in dem Text Widersprüche und Aussagen, die nicht\n   durch das mitgelieferte Material gedeckt sind.\n\n3. Nimm die Rolle eines kritischen Gegenlesers ein. Nenne die\n   3 größten Schwächen dieser Antwort."),
 ('h3', "Zweites Werkzeug als Gegenprobe"),
 ('p', "Gib dieselbe Frage einem anderen Modell oder einer klassischen Suchmaschine. Unterschiede sind ein Warnsignal und zeigen, wo du genauer nachsehen musst. Gleiche Antworten sind aber kein Beweis, weil Modelle ähnliche Trainingsdaten haben können."),
 ('warn', "Die Selbstauskunft „ich bin sicher“ eines Modells ist keine verlässliche Wahrscheinlichkeit. Nutze sie nur als Hinweis, wo du zuerst nachprüfst."),
 ('merk', "<b>Merksatz:</b> Selbstkritik des Modells ist ein Scheinwerfer, kein Gutachten."),
]),

("Kapitel 3 · Prüfroutinen", "Ein eigenes Prompt-Logbuch führen", "So wirst du von Mal zu Mal besser.", [
 ('p', "Die Anbieter empfehlen, Prompts systematisch zu testen und anhand klarer Kriterien zu vergleichen, statt nach Gefühl zu ändern. Im Alltag reicht dafür eine einfache Tabelle in einer Notiz oder Tabellenkalkulation."),
 ('table', ["Spalte|Inhalt", "Aufgabe|Was wolltest du erreichen?", "Prompt (Version)|Der Text, den du verwendet hast", "Werkzeug / Modell|Name und Datum, weil sich Modelle ändern", "Ergebnis|Gut / mittel / schlecht plus ein Satz warum", "Änderung|Was du beim nächsten Mal anders machst"]),
 ('h3', "Vorgehen"),
 ('steps', ["Lege 3 bis 5 typische Aufgaben fest, die du oft hast.", "Formuliere für jede einen Standard-Prompt nach Muster 1 bis 5.", "Ändere pro Versuch nur <b>eine</b> Sache, sonst weißt du nicht, was gewirkt hat.", "Notiere Ergebnis und Datum. Wiederhole den Test, wenn sich das Modell ändert."]),
 ('merk', "<b>Merksatz:</b> Was du aufschreibst, kannst du verbessern."),
]),

("Anhang", "Vorlagen zum Kopieren", "Drei Bausteine, die du an deine Aufgabe anpasst.", [
 ('h3', "Vorlage A: Allround-Auftrag"),
 ('pre', "Rolle: [ROLLE]\nZiel: [WAS AM ENDE VORLIEGEN SOLL]\nRahmen: [LÄNGE, TON, PUBLIKUM, WAS NICHT GEMACHT WERDEN SOLL]\nFormat: [TABELLE / LISTE / FLIESSTEXT]\nWenn dir Angaben fehlen, frage mich zuerst (maximal 5 Fragen).\nMaterial: ---BEGINN--- [TEXT] ---ENDE---"),
 ('h3', "Vorlage B: Antworten nur aus Material"),
 ('pre', "Beantworte die Frage nur anhand des folgenden Textes.\nZitiere zu jeder Aussage die passende Stelle.\nSteht die Antwort nicht im Text, schreibe: nicht im Text.\nFrage: [FRAGE]\nText: ---BEGINN--- [TEXT] ---ENDE---"),
 ('h3', "Vorlage C: Gegenlesen"),
 ('pre', "Prüfe den folgenden Text als kritischer Gegenleser.\n1. Welche Aussagen sind Fakten, die ich nachprüfen muss?\n2. Wo gibt es Widersprüche oder Lücken?\n3. Welche 3 Änderungen würden den Text am meisten verbessern?\nText: ---BEGINN--- [TEXT] ---ENDE---"),
 ('merk', "<b>Merksatz:</b> Vorlagen sparen Zeit. Die Prüfung sparst du dir damit nicht."),
]),

("Anhang", "Glossar und Quellen", "Begriffe kurz erklärt, Belege zum Nachlesen.", [
 ('dl', [("Prompt", "Der Auftrag oder die Eingabe, die du einem Sprachmodell gibst."), ("Kontext", "Alles, was das Modell in einer Unterhaltung sieht: dein Prompt, Material, bisheriger Verlauf."), ("Few-Shot", "Prompt mit einigen Beispielen für Eingabe und gewünschte Ausgabe."), ("Chain of Thought", "Schrittweises Begründen in der Antwort."), ("Halluzination", "Plausibel klingende, aber erfundene oder falsche Angabe."), ("Prompt Injection", "Anweisungen in fremdem Text, die das Modell fälschlich als Befehl behandeln könnte.")]),
 ('h3', "Quellen (zuletzt am 5.12.2026 aufgerufen)"),
 ('ul', ["OpenAI: Prompt engineering, <a href='https://platform.openai.com/docs/guides/prompt-engineering'>platform.openai.com/docs/guides/prompt-engineering</a>", "Anthropic: Prompt engineering overview, <a href='https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/overview'>docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/overview</a>", "Google: Prompt design strategies (Gemini API), <a href='https://ai.google.dev/gemini-api/docs/prompting-strategies'>ai.google.dev/gemini-api/docs/prompting-strategies</a>", "Brown et al. (2020): Language Models are Few-Shot Learners, <a href='https://arxiv.org/abs/2005.14165'>arxiv.org/abs/2005.14165</a>", "Wei et al. (2022): Chain-of-Thought Prompting Elicits Reasoning in Large Language Models, <a href='https://arxiv.org/abs/2201.11903'>arxiv.org/abs/2201.11903</a>", "Liu et al. (2023): Lost in the Middle: How Language Models Use Long Contexts, <a href='https://arxiv.org/abs/2307.03172'>arxiv.org/abs/2307.03172</a>"]),
 ('note', "Empfehlungen der Anbieter ändern sich mit neuen Modellen. Maßgeblich ist die jeweils aktuelle Dokumentation."),
]),
]
