# KI für Hobbyisten: der Einstieg – Seiteninhalte.
# page = (kicker, titel, lead, blocks); block = ('h3'|'p'|'ul'|'merk'|'warn'|'steps', inhalt)
PAGES = [
("Start", "Für wen ist dieser Guide?", "", [
 ('p', "Dieser Guide ist für alle, die KI-Werkzeuge ausprobieren wollen, ohne Informatik studiert zu haben. Du brauchst kein Vorwissen, kein kostenpflichtiges Abo und keine besondere Technik – nur ein Gerät mit Internet und ein bisschen Neugier."),
 ('p', "Der Weg: Erst verstehst du in Kürze, was ein Sprachmodell eigentlich tut. Dann lernst du die kostenlosen Werkzeuge kennen, übst das Formulieren von Aufträgen (Prompts) und wagst dich an KI auf dem eigenen Rechner. Zum Schluss: Datenschutz, typische Fallstricke und dein erstes eigenes Mini-Projekt."),
 ('merk', "<b>Merksatz:</b> Du musst nicht alles auf einmal können. Ein Kapitel pro Abend reicht – und jede Seite endet mit einem Merksatz zum Mitnehmen."),
 ('h3', "So arbeitest du mit diesem Guide"),
 ('ul', ["<b>Lesen heißt Ausprobieren:</b> Halt den Browser bereit und teste jeden Schritt direkt.",
         "<b>[Eckige Klammern]</b> in Beispielen ersetzt du durch deine eigenen Angaben.",
         "<b>Warnungen zuerst lesen:</b> Gelbe Kästen zeigen, wo Anfänger typischerweise stolpern.",
         "<b>Stand:</b> Dezember 2026. KI-Werkzeuge ändern sich schnell – Details auf den Anbieterseiten prüfen."]),
]),

("Kapitel 1 · Grundlagen", "Was ein Sprachmodell eigentlich tut", "Die wichtigste Idee des ganzen Guides – in zwei Minuten.", [
 ('p', "Ein Sprachmodell wie GPT, Gemini oder Claude ist kein Nachschlagewerk und kein Denker. Es ist ein sehr großes statistisches Muster: Es hat beim Training enorme Mengen Text gesehen und gelernt, welche Wörter typischerweise aufeinander folgen. Wenn du etwas fragst, erzeugt es Wort für Wort die Antwort, die zu deiner Frage passt – ähnlich wie die Autovervollständigung am Handy, nur ungleich mächtiger."),
 ('p', "Daraus folgt alles Weitere: Das Modell kann flüssig formulieren, übersetzen, zusammenfassen, Ideen liefern und Text umschreiben. Es „weiß“ aber nichts im menschlichen Sinn – es rechnet Wahrscheinlichkeiten. Deshalb klingt jede Antwort überzeugt, egal ob sie stimmt."),
 ('merk', "<b>Merksatz:</b> Ein Chatbot ist ein brillanter Formulierer, kein Garant für Wahrheit."),
 ('h3', "Was das für dich bedeutet"),
 ('ul', ["Für Texte, Ideen, Struktur und Sprache ist das Modell stark.",
         "Für Zahlen, Fakten, Termine und Quellen musst du nachprüfen.",
         "Je klarer dein Auftrag, desto besser das Muster, das er vervollständigt."]),
]),

("Kapitel 1 · Grundlagen", "Halluzinationen: wenn KI selbstsicher danebenliegt", "", [
 ('p', "„Halluzination“ heißt: Das Modell erfindet etwas, das plausibel klingt, aber falsch ist – ein Datum, eine Quelle, eine Funktion, manchmal ganze Bücher oder Gerichtsurteile. Das passiert, weil die Antwort aus Wahrscheinlichkeiten entsteht, nicht aus einem geprüften Wissensspeicher."),
 ('warn', "<b>Faustregel:</b> Alles, was wehtut, wenn es falsch ist – Gesundheit, Geld, Recht, Termine, Adressen, Öffnungszeiten – immer an einer zweiten, echten Quelle prüfen."),
 ('h3', "Drei Gewohnheiten, die dich schützen"),
 ('steps', ["<b>Quellen verlangen:</b> „Nenne mir die Quelle und das Datum“ – und den Link dann wirklich öffnen.",
            "<b>Stichproben machen:</b> Bei Listen (z. B. Öffnungszeiten) zwei Einträge gegenchecken.",
            "<b>Unsicherheit einfordern:</b> „Sag ehrlich, was du nicht weißt“ führt oft zu vorsichtigeren Antworten."]),
 ('merk', "<b>Merksatz:</b> Vertraue dem Ton nicht – prüfe den Inhalt, wenn es zählt."),
]),

("Kapitel 1 · Grundlagen", "Fünf Begriffe, die du ständig hören wirst", "", [
 ('h3', "Prompt"),
 ('p', "Dein Auftrag an das Modell – die Nachricht, die du eintippst. Die Qualität des Prompts entscheidet über die Qualität der Antwort."),
 ('h3', "Modell"),
 ('p', "Das trainierte System hinter dem Chatbot. GPT-x, Gemini, Claude, Llama, Mistral und andere sind Modellfamilien verschiedener Anbieter – wie Motortypen verschiedener Hersteller."),
 ('h3', "Token"),
 ('p', "Die Recheneinheit: kleine Textstücke, grob ¾ Wort. Preise und Limits werden fast immer in Token angegeben."),
 ('h3', "Kontextfenster"),
 ('p', "Wie viel Text das Modell gleichzeitig im Blick behalten kann – dein Chat plus angehängte Dokumente. Ist es voll, „vergisst“ das Modell den Anfang des Gesprächs."),
 ('h3', "API"),
 ('p', "Die Schnittstelle, über die Programme (nicht Menschen) mit dem Modell sprechen. Für den Einstieg brauchst du sie nicht – sie wird erst interessant, wenn du eigene kleine Tools baust."),
 ('merk', "<b>Merksatz:</b> Prompt rein, Token verbraucht, Antwort raus – mehr Technik braucht es am Anfang nicht."),
]),

("Kapitel 2 · Werkzeuge", "Die kostenlosen Einstiege im Überblick", "Vier Chatbots, die du heute ohne Kosten nutzen kannst (Stand Dezember 2026).", [
 ('p', "Die großen Anbieter stellen ihre Chatbots jeweils mit kostenlosem Zugang ins Web und als App. Die Freimengen und Funktionen ändern sich laufend – die folgende Übersicht zeigt die grobe Einordnung, keine Preisliste."),
 ('table', ["Werkzeug|Anbieter|Stärke für Hobbyisten",
            "ChatGPT|OpenAI|Der bekannteste Allrounder; großes Ökosystem, gute Text- und Bildfunktionen",
            "Gemini|Google|Gut eingebunden in Google-Dienste; starke Recherche- und Multimediarichtung",
            "Claude|Anthropic|Beliebt für längere Texte, sorgfältiges Formulieren und Programmierhilfe",
            "Le Chat|Mistral AI|Europäischer Anbieter; schnell, schlank, offene Modellwurzeln"]),
 ('p', "Daneben gibt es Spezialwerkzeuge für Bilder, Musik, Transkription und Recherche – dazu mehr in Kapitel 5. Für den Anfang reicht <b>ein</b> Chatbot. Wechseln kannst du jederzeit, deine Prompts funktionieren überall."),
 ('merk', "<b>Merksatz:</b> Nicht das Werkzeug entscheidet, sondern dein Auftrag. Fang mit einem an."),
]),

("Kapitel 2 · Werkzeuge", "Dein erstes Gespräch – Schritt für Schritt", "", [
 ('steps', ["<b>Konto anlegen:</b> Auf der Webseite des Anbieters (z. B. chatgpt.com, gemini.google.com, claude.ai oder chat.mistral.ai) kostenlos registrieren – E-Mail oder bestehendes Konto.",
            "<b>Ersten Prompt tippen:</b> Starte mit etwas Nützlichem statt mit einer Testfrage, z. B.: „Hilf mir, einen Wochenplan für 3 Abende zu machen. Ich habe pro Abend 1 Stunde und möchte [THEMA] lernen.“",
            "<b>Nachschärfen:</b> Antwort nicht perfekt? Sag es einfach: „Kürzer bitte“, „Mach daraus eine Tabelle“, „Erklär es einfacher“. Ein Chat ist ein Gespräch, kein Formular.",
            "<b>Ergebnis sichern:</b> Was du behalten willst, kopierst du in ein Dokument oder eine Notiz-App – Chats sind kein Archiv."]),
 ('warn', "<b>Wichtig bei der Registrierung:</b> Nutze deine normale E-Mail-Adresse, aber gib im Chat selbst keine sensiblen Daten ein (Passwörter, Bankdaten, Ausweisnummern, private Adressen Dritter). Mehr dazu in Kapitel 6."),
 ('merk', "<b>Merksatz:</b> Nicht fragen, ob es geht – fragen, wie es gut geht. Nachschärfen ist normal."),
]),

("Kapitel 2 · Werkzeuge", "Was Chatbots heute schon gut können", "", [
 ('ul', ["<b>Texte:</b> E-Mails, Zusammenfassungen, Übersetzungen, Umformulierungen in jedem Ton.",
         "<b>Ordnung:</b> Pläne, Checklisten, Tabellen, Strukturen aus chaotischen Notizen.",
         "<b>Lernen:</b> Erklärungen auf deinem Niveau, Übungsfragen, Karteikarten, Feedbacks.",
         "<b>Kreatives:</b> Ideen, Geschichten, Namen, Menüs, Geschenke, Spielabende.",
         "<b>Technik:</b> Fehlermeldungen erklären, einfache Programme schreiben, Anleitungen bauen."]),
 ('p', "Viele Chatbots können außerdem Bilder analysieren (Foto hochladen: „Was ist das für eine Pflanze?“) und Bilder erzeugen. Was genau im kostenlosen Zugang enthalten ist, steht in den Anbieter-Infos – und ändert sich häufig."),
 ('merk', "<b>Merksatz:</b> Der beste Einsatz ist der, der dir heute eine halbe Stunde spart."),
]),

("Kapitel 3 · Prompting", "Die vier Zutaten eines guten Prompts", "", [
 ('p', "Fast jeder schwache Prompt scheitert an derselben Stelle: Er lässt das Modell raten. Vier Angaben machen aus Raten Treffen:"),
 ('steps', ["<b>Kontext:</b> Wer bist du, worum geht es? „Ich organisiere das 60.-Geburtstagsessen meiner Mutter für 12 Gäste.“",
            "<b>Aufgabe:</b> Was genau soll rauskommen? „Erstelle einen Zeitplan für den Abend.“",
            "<b>Format:</b> Wie soll es aussehen? „Als Tabelle mit Uhrzeit, Programmpunkt und wer ihn übernimmt.“",
            "<b>Grenzen & Stil:</b> Was gilt es zu beachten? „Maximal 5 Programmpunkte, kein Karaoke, lockere Sprache.“"]),
 ('merk', "<b>Merksatz:</b> Kontext + Aufgabe + Format + Grenzen. Vier Sätze, die alles verändern."),
 ('p', "Du musst nicht alle vier in jeden Prompt packen – aber wenn eine Antwort danebenliegt, fehlt fast immer eine davon."),
]),

("Kapitel 3 · Prompting", "Vorher / Nachher: schwach wird stark", "", [
 ('h3', "Beispiel 1: E-Mail"),
 ('p', "<b>Schwach:</b> „Schreib eine E-Mail an meinen Vermieter.“<br><b>Stark:</b> „Schreib eine kurze, sachliche E-Mail an meinen Vermieter: Die Heizung im Bad fällt seit [DATUM] aus. Bitte um Reparatur-Termin diese Woche. Freundlicher Ton, keine Drohung mit Mietminderung.“"),
 ('h3', "Beispiel 2: Lernen"),
 ('p', "<b>Schwach:</b> „Erklär mir Fotosynthese.“<br><b>Stark:</b> „Erklär mir Fotosynthese so, dass ich es meiner 10-jährigen Nichte weitererklären kann. Mit einem Alltagsvergleich und einem Merksatz am Ende.“"),
 ('h3', "Beispiel 3: Ideen"),
 ('p', "<b>Schwach:</b> „Was kann ich am Wochenende machen?“<br><b>Stark:</b> „Ich bin in [ORT], Budget 20 Euro, Wetter Regen. Schlage 5 Aktivitäten vor: 3 für drinnen, 2 trotz Regen draußen, keine Museumsvorschläge – ich war in allen.“"),
 ('merk', "<b>Merksatz:</b> Jede Angabe, die du weglässt, füllt das Modell mit Durchschnitt."),
]),

("Kapitel 3 · Prompting", "Die fünf häufigsten Anfängerfehler", "", [
 ('steps', ["<b>Zu vage fragen:</b> „Hilf mir beim Bewerbungsschreiben“ ohne Stelle, ohne eigene Stärken. Das Ergebnis: generisch. Gib die Stellenanzeige und 3 echte Punkte über dich mit.",
            "<b>Alles auf einmal wollen:</b> „Plane meine Hochzeit“ liefert Oberfläche. Besser in Etappen: erst Budget, dann Location-Fragen, dann Zeitplan.",
            "<b>Die erste Antwort akzeptieren:</b> Prompting ist Iteration. „Mach es kürzer, herzlicher, mit weniger Fachwörtern“ ist kein Nörgeln, sondern der Normalfall.",
            "<b>Fakten ungeprüft übernehmen:</b> Gerade bei Zahlen, Terminen und Quellen. Prüfen, was zählt (siehe Kapitel 1).",
            "<b>Private Daten reinkippen:</b> Namen von Kollegen, Adressen, Gesundheitsdetails gehören nicht in den Chat. Anonymisiere: „Kollege A“ statt echter Namen."]),
 ('merk', "<b>Merksatz:</b> Der Prompt ist der erste Entwurf – die Antwort auch."),
]),

("Kapitel 3 · Prompting", "Drei Tricks, die Profis ständig nutzen", "", [
 ('h3', "1. Rollen geben"),
 ('p', "„Du bist eine erfahrene Steuer-Fachredakteurin und erklärst Anfängern …“ – die Rolle stellt Ton, Niveau und Blickwinkel ein. Sie zaubert kein neues Wissen, aber sie sortiert die Antwort."),
 ('h3', "2. Erst fragen lassen"),
 ('p', "„Bevor du loslegst: Stell mir 5 Fragen, die du für ein gutes Ergebnis brauchst.“ Damit holst du den Kontext, den du vergessen hättest. Besonders stark bei Texten, Plänen und Empfehlungen."),
 ('h3', "3. Beispiele mitgeben"),
 ('p', "Zeig ein Muster: „So soll es aussehen: [BEISPIEL]. Mach dasselbe für [NEUER FALL].“ Modelle imitieren Muster zuverlässiger als Beschreibungen – Profis nennen das Few-Shot."),
 ('merk', "<b>Merksatz:</b> Rolle für den Ton, Fragen für den Kontext, Beispiele fürs Format."),
]),

("Kapitel 4 · Lokal & unabhängig", "KI auf dem eigenen Rechner: warum?", "", [
 ('p', "Neben den Chatbots in der Cloud gibt es offene Modelle, die komplett auf deinem eigenen Computer laufen – etwa aus den Familien Llama (Meta), Qwen (Alibaba), Mistral und Gemma (Google). Werkzeuge wie <b>Ollama</b> oder <b>LM Studio</b> machen die Installation zur Sache von Minuten."),
 ('h3', "Die Vorteile"),
 ('ul', ["<b>Privatsphäre:</b> Deine Eingaben bleiben auf deinem Gerät – nichts geht an einen Anbieter.",
         "<b>Kosten:</b> Nach dem Setup kostenlos, keine Abos, keine Limits.",
         "<b>Offline:</b> Funktioniert ohne Internet, etwa im Zug."]),
 ('h3', "Die Grenzen"),
 ('ul', ["<b>Hardware:</b> Größere Modelle brauchen aktuelle Rechner mit viel Arbeitsspeicher; kleine laufen auf normalen Laptops, sind aber schwächer.",
         "<b>Leistung:</b> Die besten Cloud-Modelle sind bei schweren Aufgaben meist stärker.",
         "<b>Pflege:</b> Updates und Modellauswahl liegen bei dir."]),
 ('merk', "<b>Merksatz:</b> Lokal heißt: deine Daten, dein Tempo, deine Verantwortung."),
]),

("Kapitel 4 · Lokal & unabhängig", "Ollama und LM Studio im Überblick", "", [
 ('table', ["Werkzeug|Für wen|Besonderheit",
            "Ollama|Alle, die es schlank mögen|Läuft im Hintergrund, Modelle per Befehl laden, große Auswahl, Basis vieler anderer Tools",
            "LM Studio|Alle, die es grafisch mögen|Programm mit Oberfläche: Modell suchen, laden, chatten – alles mit Klicks"]),
 ('p', "Beide sind kostenlos und laden „Gewichte“ offener Modelle aus dem Netz (meist von huggingface.co, dem zentralen Modell-Archiv). Dateigrößen reichen von etwa 2 GB für kleine bis weit über 20 GB für große Modelle."),
 ('warn', "<b>Ehrlicher Hinweis:</b> Ob ein Modell flüssig läuft, hängt von deinem Rechner ab. Faustregel: Je mehr Arbeitsspeicher (RAM) frei ist, desto größere Modelle laufen. Fang klein an (Modelle mit „3B“ bis „8B“ im Namen) und taste dich hoch."),
 ('merk', "<b>Merksatz:</b> LM Studio zum Klicken, Ollama zum Verbinden – die Modelle darunter sind dieselben."),
]),

("Kapitel 4 · Lokal & unabhängig", "Dein erstes lokales Modell – der grobe Ablauf", "", [
 ('steps', ["<b>Installieren:</b> LM Studio (lmstudio.ai) oder Ollama (ollama.com) von der offiziellen Seite laden und installieren.",
            "<b>Modell wählen:</b> In der Modellsuche ein kleines, aktuelles Alltagsmodell suchen (z. B. aus den Serien Llama, Qwen, Mistral oder Gemma – achte auf Download-Zahlen und Aktualität).",
            "<b>Laden:</b> Die Datei herunterladen – je nach Modell einige Gigabyte, also Zeit und Speicherplatz einplanen.",
            "<b>Chatten:</b> Loslegen wie im Cloud-Chatbot. Testfrage: „Fasse die Regeln von [SPIEL] in 5 Sätzen zusammen.“",
            "<b>Prüfen:</b> Vergleiche die Antwort mit der deines Cloud-Chatbots. Du spürst sofort, was Größe und Rechenzentrum ausmachen."]),
 ('merk', "<b>Merksatz:</b> Klein anfangen, vergleichen, staunen – lokale KI ist heute ein Nachmittagsprojekt."),
]),

("Kapitel 5 · Bilder & mehr", "Bilder erzeugen: so beschreibst du Motive", "", [
 ('p', "Bildfunktionen stecken heute direkt in den großen Chatbots und in eigenen Werkzeugen. Das Prinzip ist überall dasselbe: Du beschreibst, das Modell rendert. Der Unterschied zwischen Zufall und Treffer liegt in der Beschreibung."),
 ('h3', "Die vier Ebenen einer guten Bildbeschreibung"),
 ('steps', ["<b>Motiv:</b> Was ist zu sehen? „Eine Hündin mit Frisbee im Herbstwald.“",
            "<b>Stil:</b> Wie soll es aussehen? „Aquarell“, „Foto, 50-mm-Objektiv“, „Pixel-Art“, „Flaches Vektor-Poster“.",
            "<b>Stimmung & Licht:</b> „Warmes Abendlicht“, „neblig und ruhig“, „knallige Farben“.",
            "<b>Format & Zweck:</b> „Querformat für einen Blog-Header, viel freie Fläche links für Text.“"]),
 ('warn', "<b>Recht & Anstand:</b> Erzeuge keine täuschend echten Bilder von echten Personen ohne deren Einverständnis und keine Markenlogos für kommerzielle Zwecke. Für öffentliche Nutzung gelten außerdem die Regeln des jeweiligen Dienstes – sie unterscheiden sich."),
 ('merk', "<b>Merksatz:</b> Motiv, Stil, Licht, Format – vier Wörter im Kopf, die jedes Bild verbessern."),
]),

("Kapitel 5 · Bilder & mehr", "Mehr als Chat: drei Werkzeug-Arten zum Kennenlernen", "", [
 ('h3', "Transkription (Audio → Text)"),
 ('p', "Werkzeuge auf Basis offener Modelle wie Whisper wandeln Sprachnotizen, Interviews und Meeting-Aufnahmen in Text um – lokal oder als Dienst. Ideal, um Gedanken per Diktat festzuhalten und dann per Chatbot zu sortieren."),
 ('h3', "Recherche-Assistenten"),
 ('p', "Manche Dienste durchsuchen live das Web und zeigen Quellen direkt an. Das ist bequemer als ein reines Modell-Gedächtnis – die Quellen musst du trotzdem selbst anklicken und bewerten."),
 ('h3', "Text-to-Speech (Text → Stimme)"),
 ('p', "Aus Text wird gesprochene Sprache: Artikel als Hörbuch, eigene Texte als Probe beim Vorlesen. Auch hier gilt: Stimmen echter Menschen nicht ohne Einwilligung nachbauen."),
 ('merk', "<b>Merksatz:</b> Chatten ist der Anfang – Hören, Sehen und Diktieren machen KI alltagstauglich."),
]),

("Kapitel 6 · Datenschutz", "Was du nie in einen Chatbot tippst", "", [
 ('p', "Alles, was du eingibst, landet beim Anbieter des Dienstes – und kann je nach Tarif und Einstellung zur Verbesserung der Modelle genutzt werden. Selbst wenn nicht: Chats sind keine Tresore."),
 ('h3', "Die rote Liste"),
 ('ul', ["Passwörter, Zugangscodes, Kreditkarten- und Bankdaten",
         "Ausweisnummern, Steuer-ID, Versicherungsnummern",
         "Gesundheitsdaten – deine und erst recht die anderer",
         "Private Daten Dritter: Adressen, Fotos, Nachrichten von Kollegen, Kundendaten",
         "Interna aus deinem Job, die einer Vertraulichkeit unterliegen"]),
 ('h3', "Die grüne Alternative"),
 ('p', "Anonymisiere: „ein Freund, 34, Bürojob“ statt echter Namen und Details. Für wirklich private Texte gibt es lokale Modelle (Kapitel 4) – die verlassen dein Gerät nicht."),
 ('merk', "<b>Merksatz:</b> Schreib nichts in den Chat, was du nicht auch auf eine Postkarte setzen würdest."),
]),

("Kapitel 6 · Datenschutz", "Drei Einstellungen, die du heute prüfst", "", [
 ('steps', ["<b>Trainingsnutzung:</b> Die großen Anbieter haben Einstellungen, ob deine Chats zur Modellverbesserung verwendet werden dürfen. Such in den Einstellungen nach „Daten“, „Privatsphäre“ oder „Training“ und entscheide bewusst.",
            "<b>Chat-Verlauf:</b> Prüfe, wie du einzelne Chats löschst – und lösche, was du nicht mehr brauchst. Ein aufgeräumter Verlauf ist auch praktisch.",
            "<b>Konto absichern:</b> Starkes Passwort (besser: Passwort-Manager) und Zwei-Faktor-Anmeldung, wenn angeboten. Dein Chatverlauf erzählt viel über dich – schütze ihn wie dein E-Mail-Konto."]),
 ('p', "Wo genau die Schalter sitzen, ändert sich mit jeder Version. Die offiziellen Hilfeseiten der Anbieter zeigen den aktuellen Weg – die Linksammlung am Ende hilft beim Einstieg."),
 ('merk', "<b>Merksatz:</b> Zehn Minuten Einstellungen sind die beste Datenschutz-Investition dieses Jahres."),
]),

("Kapitel 6 · Datenschutz", "Betrug mit KI erkennen", "", [
 ('p', "Dieselbe Technik, die dir beim Schreiben hilft, nutzen auch Betrüger: gefälschte Stimmen am Telefon, täuschend echte Nachrichten, perfekt formulierte Phishing-Mails. Die gute Nachricht: Die Gegenmittel sind altmodisch und wirksam."),
 ('h3', "Die drei Schutzgewohnheiten"),
 ('steps', ["<b>Stimmen zweifeln:</b> Ruft „die Enkelin“ oder „die Bank“ mit Dringlichkeit an? Auflegen, über die bekannte Nummer selbst zurückrufen. Familien-Codewort vereinbaren.",
            "<b>Links misstrauen:</b> Paket-SMS, Gewinn-Nachricht, „Konto gesperrt“? Nicht klicken – die App oder Webseite des Anbieters selbst öffnen.",
            "<b>Tempo rausnehmen:</b> Jede Masche drängt („sofort“, „geheim“, „letzte Frist“). Dringlichkeit ist das lauteste Warnsignal."]),
 ('merk', "<b>Merksatz:</b> Echt ist, was du selbst anrufst und selbst aufrufst – nicht, was dich anspringt."),
]),

("Kapitel 7 · Fallstricke", "Wenn KI Fakten erfindet: der Prüf-Workflow", "", [
 ('p', "Du brauchst kein Misstrauen gegen alles – nur einen Ablauf für die Momente, in denen es auf Richtigkeit ankommt."),
 ('steps', ["<b>Quelle verlangen:</b> „Woher stammt die Angabe? Nenne Titel und Datum.“ Keine Quelle = unbelegt.",
            "<b>Quelle öffnen:</b> Klick den Link wirklich an. Existiert die Seite? Sagt sie das Behauptete? Steht das Datum da?",
            "<b>Gegenprobe:</b> Such die Kernaussage einmal selbst im Web. Zwei unabhängige Treffer machen eine Angabe brauchbar.",
            "<b>Bei Streit: Anbieter/Original:</b> Für Gesetze die amtliche Fassung, für Produktdaten die Herstellerseite, für Termine der Veranstalter."]),
 ('merk', "<b>Merksatz:</b> Eine Minute Gegenprobe schlägt eine Stunde Vertrauen."),
]),

("Kapitel 7 · Fallstricke", "Urheberrecht und Fairness – kurz und ehrlich", "", [
 ('p', "Diese Seite ersetzt keine Rechtsberatung, aber drei Grundregeln sollte jeder Hobby-Nutzer kennen:"),
 ('ul', ["<b>Stil ja, Werk nein:</b> „Ein Poster im Stil von Studio Ghibli“ ist heikel; „im Stil der Ukiyo-e-Holzschnitte“ ist frei. Lebende Künstler namentlich imitieren ist unfair – und rechtlich umstritten.",
         "<b>KI-Text ist ein Entwurf:</b> Was du veröffentlichst, trägt deinen Namen und deine Verantwortung. Prüfe, überarbeite, kennzeichne, wo es angebracht ist.",
         "<b>Fremde Inhalte bleiben fremd:</b> Ganze Artikel, Liedtexte oder Buchkapitel per Prompt nachbauen zu lassen ist keine Grauzone – es ist eine schlechte Idee."]),
 ('merk', "<b>Merksatz:</b> Nutze KI als Werkzeug für deine Arbeit, nicht als Abkürzung durch die Arbeit anderer."),
]),

("Kapitel 7 · Fallstricke", "Kostenfallen: worauf du achtest", "", [
 ('h3', "Abo vs. Freimenge"),
 ('p', "Kostenlose Zugänge reichen für fast alles in diesem Guide. Abos lohnen sich erst bei täglicher, intensiver Nutzung. Probe-Abos mit Kalender-Erinnerung zur Kündigungsfrist testen, nicht auf Verdacht."),
 ('h3', "API ist kein Abo"),
 ('p', "Wer später eigene Tools baut, zahlt bei APIs pro Verbrauch (Token). Ohne Limit-Einstellung kann ein fehlerhaftes Skript teuer werden. Grundregel: Erst Budget-Obergrenze setzen, dann experimentieren."),
 ('h3', "App-Store-Fallen"),
 ('p', "Viele Apps im App Store werben mit „KI“ und verkaufen teure Wochen-Abos für Funktionen, die die großen Anbieter kostenlos liefern. Prüfe vor jedem Abo: Bekomme ich das bei ChatGPT, Gemini, Claude oder Le Chat gratis?"),
 ('merk', "<b>Merksatz:</b> Erst kostenlos meistern, dann bezahlen – und jedes Abo mit Enddatum testen."),
]),

("Kapitel 8 · Dein Projekt", "Dein erstes Projekt: der persönliche Wochenplaner", "", [
 ('p', "Zum Abschluss baust du etwas Eigenes – nicht zum Programmierenlernen, sondern als Alltagswerkzeug: einen wiederkehrenden Wochenplaner, den dein Chatbot jeden Sonntag neu füllt."),
 ('h3', "So sieht das fertige Ergebnis aus"),
 ('p', "Ein Prompt-Baustein (in deinen Notizen gespeichert), der deine festen Termine, deine Energie-Kurve und deine Regeln kennt. Jeden Sonntag fügst du nur die Termine der Woche ein – und bekommst einen realistischen Plan."),
 ('merk', "<b>Merksatz:</b> Ein guter gespeicherter Prompt ist ein Werkzeug, das du selbst gebaut hast."),
]),

("Kapitel 8 · Dein Projekt", "Schritt für Schritt gebaut", "", [
 ('steps', ["<b>Vorrat sammeln:</b> Schreib in deine Notizen-App: feste Termine (Arbeit, Sport), deine produktiven Stunden („morgens 2 Stunden Fokus“) und deine Regeln („freitags nichts Schweres“).",
            "<b>Meister-Prompt bauen:</b> „Du bist mein Wochenplaner. Festes: [LISTE]. Regeln: [LISTE]. Jeden Sonntag schicke ich dir die Termine der Woche – du baust einen Tagesplan mit maximal 3 Fokus-Aufgaben pro Tag und 15 Minuten Puffer zwischen Terminen.“",
            "<b>Testlauf:</b> Füg die kommende Woche ein und prüf den Plan: Passt er zu deinem echten Leben? Regeln nachschärfen, bis er passt.",
            "<b>Ritual setzen:</b> Kalender-Erinnerung „Sonntag 18 Uhr: Plan bauen“. Nach 4 Wochen weißt du, was das Tool kann – und was du ergänzen willst."]),
 ('p', "Dieselbe Bauanleitung funktioniert für Essenspläne, Lernpläne und Putzpläne: fester Meister-Prompt plus kleine wöchentliche Eingabe."),
 ('merk', "<b>Merksatz:</b> Werkzeug gebaut. Nächstes Projekt: deins."),
]),

("Kapitel 8 · Dein Projekt", "Dein Prompt-Tagebuch", "", [
 ('p', "Der schnellste Weg, besser zu werden, ist erstaunlich analog: Sammle, was funktioniert."),
 ('h3', "Das System"),
 ('ul', ["<b>Eine Notiz:</b> „Prompts, die funktionieren“ – jeder Treffer wird mit Datum und Zweck hineinkopiert.",
         "<b>Bewerten:</b> Hinter jedem Prompt ein kurzes ✅ oder ❌ und warum. Nach einem Monat siehst du Muster.",
         "<b>Recyceln:</b> Gute Prompts sind Bausteine. Der Lernplan-Prompt wird zum Deutschkurs-Prompt wird zum Gitarren-Prompt."]),
 ('p', "Wenn du magst, starte mit den 120 getesteten Prompts aus der Schwester-Sammlung dieses Guides („Prompt-Bibliothek Alltag“) – sie sind genau für dieses Tagebuch gedacht."),
 ('merk', "<b>Merksatz:</b> Wer sammelt, muss nicht raten. Dein Archiv ist dein Vorsprung."),
]),

("Anhang", "Glossar", "Die Begriffe dieses Guides zum Nachschlagen.", [
 ('dl', [("Chatbot","Programm, mit dem du dich per Text mit einem KI-Modell unterhältst (z. B. ChatGPT, Gemini, Claude, Le Chat)."),
        ("Halluzination","Selbstsicher vorgetragene, aber falsche oder erfundene Angabe eines Modells."),
        ("Kontextfenster","Menge an Text, die das Modell gleichzeitig berücksichtigen kann."),
        ("Modell","Das trainierte KI-System hinter einem Werkzeug; oft in Familien und Größen erhältlich."),
        ("Offene Gewichte / Open Weights","Modelle, deren Dateien frei herunterladbar sind und lokal laufen können (z. B. Llama, Qwen, Mistral, Gemma)."),
        ("Prompt","Dein Auftrag an das Modell – die Eingabe, die du formulierst."),
        ("Token","Recheneinheit aus Textstücken (grob ¾ Wort); Grundlage für Preise und Limits."),
        ("Training","Der Prozess, mit dem ein Modell aus Textdaten Muster lernt."),
        ("Transkription","Automatische Umwandlung von gesprochener Sprache in Text."),
        ("Few-Shot","Technik: Dem Modell 1–3 Beispiele des Wunschformats mitgeben, das es dann imitiert."),
        ("API","Programmierschnittstelle, über die Software (statt Menschen) mit einem Modell spricht; Abrechnung meist pro Token."),
        ("Deepfake","Täuschend echtes, künstlich erzeugtes Bild, Audio oder Video einer echten Person.")]),
]),

("Anhang", "Quellen & Einstiegslinks", "Offizielle Seiten der genannten Werkzeuge (Stand Dezember 2026).", [
 ('p', "Dieser Guide nennt bewusst keine Versionen und Preise im Detail – beides ändert sich zu schnell. Die verlässliche Quelle ist immer die Anbieterseite:"),
 ('ul', ["ChatGPT (OpenAI): chatgpt.com und openai.com",
         "Gemini (Google): gemini.google.com",
         "Claude (Anthropic): claude.ai und anthropic.com",
         "Le Chat (Mistral AI): chat.mistral.ai und mistral.ai",
         "LM Studio (lokale Modelle, grafisch): lmstudio.ai",
         "Ollama (lokale Modelle, Basis-Tool): ollama.com",
         "Hugging Face (Modell-Archiv für offene Modelle): huggingface.co"]),
 ('p', "<b>Modell-Steckbriefe:</b> Die Portraits der wichtigsten Modelle – mit Quellen und Abrufdaten – findest du im Modell-Radar auf <a href='https://intelligenz-welt.de/modelle/'>intelligenz-welt.de</a> und im Sammelband „Alle Modell-Portraits 2026“."),
 ('warn', "<b>Wichtig:</b> Lade Software nur von den offiziellen Seiten. Anzeigen und Kopien mit ähnlichen Namen sind eine bekannte Falle."),
]),
]
