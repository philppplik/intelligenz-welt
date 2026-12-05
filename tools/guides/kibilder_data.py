# KI-Bilder erstellen: Einsteiger-Guide – Seiteninhalte.
# page = (kicker, titel, lead, blocks); block = ('h3'|'p'|'ul'|'merk'|'warn'|'steps'|'table', inhalt)
PAGES = [
("Start", "Für wen ist dieser Guide?", "", [
 ('p', "Du hast die beeindruckenden KI-Bilder im Netz gesehen und willst wissen, wie das geht? Dieser Guide bringt dich von null zum ersten eigenen Bild – und weiter zu Bildern, die wirklich nach deinen Vorstellungen aussehen. Du brauchst kein Vorwissen, kein Grafikprogramm und kein teures Abo."),
 ('p', "Der Weg: Erst verstehst du kurz, wie ein Bildmodell arbeitet. Dann lernst du die wichtigsten Werkzeuge kennen, baust Schritt für Schritt gute Prompts, probierst acht Stile aus und bekommst einen klaren Workflow an die Hand. Das Rechts-Kapitel erklärt verständlich, was du bei Urheberrecht, Persönlichkeitsrechten und der Kennzeichnungspflicht beachten musst."),
 ('merk', "<b>Merksatz:</b> KI-Bilder sind kein Zufallsfeuerwerk. Wer weiß, wie er fragt, bekommt, was er will."),
 ('h3', "So arbeitest du mit diesem Guide"),
 ('ul', ["<b>Ausprobieren statt nur lesen:</b> Halte ein Bild-Werkzeug offen und teste jedes Beispiel sofort.",
         "<b>[Eckige Klammern]</b> in Beispiel-Prompts ersetzt du durch deine eigenen Angaben.",
         "<b>Gelbe Kästen zuerst lesen:</b> Dort stehen die typischen Stolpersteine – gerade auch im Recht.",
         "<b>Stand:</b> Dezember 2026. Werkzeuge und Rechtslage entwickeln sich weiter; Details auf den verlinkten Quellen prüfen."]),
]),

("Kapitel 1 · Grundlagen", "Wie ein KI-Bild entsteht", "Die wichtigste Idee des ganzen Guides – in zwei Minuten.", [
 ('p', "Moderne Bildmodelle wie DALL·E, Imagen, Stable Diffusion, Flux oder Midjourney arbeiten nach einem ähnlichen Prinzip: Beim Training haben sie Millionen Bilder mit ihren Beschreibungen gesehen und gelernt, wie Text und Bild zusammenhängen. Danach können sie aus reinem Bildrauschen – Pixel-Statik wie auf einem alten Fernseher – Schritt für Schritt ein Bild formen, das zu deiner Beschreibung passt."),
 ('p', "Deshalb ist deine Beschreibung (der Prompt) alles: Das Modell hat keine Absicht und keinen eigenen Geschmack. Es formt aus dem Rauschen genau das, was statistisch zu deinen Worten passt. Vage Worte ergeben Zufallsbilder, präzise Worte ergeben dein Bild."),
 ('merk', "<b>Merksatz:</b> Das Modell liefert nicht „ein schönes Bild“, sondern das Bild zu deinen Worten. Wer präzise beschreibt, steuert das Ergebnis."),
 ('h3', "Was Bildmodelle gut können – und was nicht"),
 ('ul', ["<b>Stark:</b> Stimmungen, Stile, Motive kombinieren, blitzschnell Varianten liefern.",
         "<b>Schwierig:</b> langer lesbarer Text im Bild, exakte Anzahlen („genau sieben Finger“), sehr spezifische reale Orte oder Produkte.",
         "<b>Nicht möglich:</b> Wissen. Das Modell kennt deine Absicht nicht – nur deine Worte."]),
]),

("Kapitel 1 · Grundlagen", "Sechs Begriffe, die du ständig hören wirst", "", [
 ('h3', "Prompt"),
 ('p', "Deine Bildbeschreibung – der Text, den du eintippst. Er entscheidet über Motiv, Stil, Licht und Qualität des Ergebnisses."),
 ('h3', "Negativ-Prompt"),
 ('p', "Eine Liste von Dingen, die im Bild <i>nicht</i> vorkommen sollen, etwa „kein Text, keine Wasserzeichen, keine verformten Hände“. Vor allem bei Stable Diffusion und Flux üblich."),
 ('h3', "Seed"),
 ('p', "Die Startzahl des Zufallsgenerators. Gleicher Prompt plus gleicher Seed ergibt bei vielen Werkzeugen das gleiche Bild – praktisch, um gezielt kleine Änderungen zu testen."),
 ('h3', "Seitenverhältnis (Aspect Ratio)"),
 ('p', "Das Format des Bildes: 1:1 (quadratisch), 3:2 oder 16:9 (Querformat), 2:3 oder 9:16 (Hochformat). Lege es fest, bevor du erzeugst – nachträgliches Zuschneiden kostet Bildinhalt."),
 ('h3', "Upscale / Auflösung"),
 ('p', "Viele Werkzeuge erzeugen erst klein und rechnen das Bild danach hoch (Upscale). Für Druck oder große Darstellung immer die höchste verfügbare Auflösung wählen."),
 ('h3', "Stil-Referenz"),
 ('p', "Ein Begriff oder Beispielbild, das den Stil vorgibt – etwa „Aquarell“, „3D-Render“ oder ein hochgeladenes Foto als Vorlage. Manche Werkzeuge nennen das Image-Prompt oder Style Reference."),
]),

("Kapitel 2 · Werkzeuge", "Die Werkzeug-Landschaft im Überblick", "Vier Wege zum KI-Bild – und welcher zu dir passt.", [
 ('p', "Es gibt Dutzende Bild-Werkzeuge, aber vier Gruppen, in die sie fallen. Die Tabelle zeigt bekannte Beispiele. Preise und Funktionen ändern sich laufend – den aktuellen Stand findest du auf den Anbieterseiten (Links im Quellenteil)."),
 ('table', "Gruppe|Beispiele|Typische Stärke\n"
           "Chatbots mit Bildfunktion|ChatGPT (OpenAI), Gemini (Google)|Bild per Dialog bauen, Korrekturen in ganzen Sätzen\n"
           "Dedizierte Bild-Dienste|Midjourney, Ideogram, Adobe Firefly|Feinkontrolle, Stil-Presets, konsistente Ergebnisse\n"
           "Kostenlose Web-Werkzeuge|Microsoft Designer (Bilderstellung)|ohne Installation und Konto-Kosten loslegen\n"
           "Offene Modelle lokal|Stable Diffusion, Flux (z. B. über ComfyUI)|volle Kontrolle, keine Inhaltsfilter des Anbieters, eigener Rechner"),
 ('merk', "<b>Merksatz:</b> Für den Einstieg reicht ein kostenloser Zugang bei einem Chatbot oder Microsoft Designer. Lokale Modelle sind das Ziel für später – nicht der Anfang."),
 ('warn', "<b>Achtung Abofalle:</b> Manche Dienste verkaufen „Credits“. Teste zuerst den kostenlosen Umfang und lies vor jeder Zahlung, ob ein Abo entsteht und wie du es kündigst."),
]),

("Kapitel 2 · Werkzeuge", "Drei Wege zum ersten Bild – Schritt für Schritt", "", [
 ('h3', "Weg 1: Über einen Chatbot"),
 ('steps', ["ChatGPT oder Gemini im Browser öffnen und ein Konto anlegen.",
            "In den Chat schreiben: „Erstelle ein Bild: [deine Beschreibung]“.",
            "Mit dem Ergebnis weiterdialogieren: „Mach den Himmel dunkler“, „mehr Tiefgang“, „ohne Menschen“."]),
 ('h3', "Weg 2: Über einen Bild-Dienst"),
 ('steps', ["Dienst wie Microsoft Designer, Ideogram oder Midjourney öffnen.",
            "Prompt in das Bildfeld tippen und Seitenverhältnis wählen.",
            "Aus den Vorschlägen die beste Variante wählen und verfeinern oder hochskalieren."]),
 ('h3', "Weg 3: Lokal auf dem eigenen Rechner (für Fortgeschrittene)"),
 ('steps', ["Ein offenes Modell (Stable Diffusion oder Flux) und eine Oberfläche wie ComfyUI installieren.",
            "Prompt und Negativ-Prompt eintragen, Seed notieren.",
            "Ergebnisse speichern – sie liegen komplett auf deinem Rechner."]),
 ('merk', "<b>Merksatz:</b> Dialog-Weg für Einsteiger, Dienst-Weg für Stil-Kontrolle, lokaler Weg für volle Unabhängigkeit."),
]),

("Kapitel 3 · Prompts", "Die Anatomie eines guten Bild-Prompts", "Fünf Bausteine – in dieser Reihenfolge.", [
 ('p', "Ein guter Bild-Prompt ist wie eine Regieanweisung. Er besteht aus fünf Bausteinen; du darfst Bausteine weglassen, aber die Reihenfolge Motiv → Stil → Licht → Perspektive → Details hat sich bewährt, weil die wichtigsten Angaben zuerst kommen."),
 ('ul', ["<b>1. Motiv:</b> Was ist zu sehen? „ein rotes Fahrrad an einer Hauswand“",
         "<b>2. Stil:</b> Wie sieht es aus? „als Aquarell“, „Fotografie“, „3D-Render“",
         "<b>3. Licht und Stimmung:</b> „goldenes Abendlicht“, „nebliger Morgen“, „studiotauglich ausgeleuchtet“",
         "<b>4. Kamera und Perspektive:</b> „aus der Vogelperspektive“, „Porträt, 85-mm-Objektiv“, „Makroaufnahme“",
         "<b>5. Details und Qualität:</b> „hochdetailliert“, „flaches Tiefenschärfe-Verlauf im Hintergrund“"]),
 ('h3', "Voll zusammengesetzt"),
 ('p', "<i>„Ein rotes Fahrrad an einer alten Hauswand, als Aquarell gemalt, weiches Morgenlicht, leicht von unten fotografiert, feine Farbverläufe, hochdetailliert.“</i>"),
 ('merk', "<b>Merksatz:</b> Schreibe den Prompt wie einen Auftrag an eine Fotografin oder einen Illustrator – nicht wie eine Google-Suche."),
]),

("Kapitel 3 · Prompts", "Vom Rohling zum fertigen Prompt: ein echtes Beispiel", "", [
 ('p', "Sieh dir an, wie ein Prompt wächst. Jede Stufe ergänzt einen Baustein aus der Anatomie – und das Bild wird jedes Mal näher an der Vorstellung."),
 ('h3', "Stufe 1 – das nackte Motiv"),
 ('p', "<i>„ein Leuchtturm“</i> → Du bekommt irgendeinen Leuchtturm: Stil, Licht und Stimmung würfelt das Modell."),
 ('h3', "Stufe 2 – plus Stil und Umgebung"),
 ('p', "<i>„ein weißer Leuchtturm auf einer felsigen Klippe an der Nordsee, als stimmungsvolle Fotografie“</i> → Jetzt gibt es eine Richtung: realistisch, konkrete Szene."),
 ('h3', "Stufe 3 – plus Licht, Perspektive, Details"),
 ('p', "<i>„Ein weißer Leuchtturm auf einer felsigen Klippe an der Nordsee, stimmungsvolle Fotografie, aufziehender Sturm, dramatische Wolken, Wellen brechen an den Felsen, Weitwinkelaufnahme vom Strand aus, kühle Farbtöne, hochdetailliert“</i> → Das ist Regie: Du hast Wetter, Dramatik und Blickwinkel festgelegt."),
 ('warn', "<b>Nicht überladen:</b> Widersprüche verwirren das Modell („sonnig und stürmisch“, „Nacht bei hellem Mittagslicht“). Lieber drei klare Angaben als zehn unklare."),
 ('merk', "<b>Merksatz:</b> Baue den Prompt in Stufen und prüfe nach jeder Stufe, was das Bild tut. So lernst du am schnellsten."),
]),

("Kapitel 3 · Prompts", "Stellschrauben, die Profis nutzen", "", [
 ('h3', "Negativ-Prompts"),
 ('p', "Wo das Werkzeug sie anbietet (Stable Diffusion, Flux, ComfyUI), liste auf, was stört: <i>„kein Text, keine Wasserzeichen, keine verformten Hände, keine Unschärfe“</i>. Das spart viele Versuche."),
 ('h3', "Gewichte und Betonung"),
 ('p', "Manche Oberflächen erlauben, Begriffe zu betonen, etwa mit Klammern oder Doppelpunkten („(Nebel:1.3)“). Die genaue Syntax unterscheidet sich je nach Werkzeug – ein Blick in die Anbieter-Hilfe lohnt sich."),
 ('h3', "Seed sichern"),
 ('p', "Gefällt dir ein Bild, notiere den Seed (steht meist in den Bild-Details). Mit demselben Seed testest du gezielt einzelne Wortänderungen, statt jedes Mal neu zu würfeln."),
 ('h3', "Referenzbilder"),
 ('p', "Viele Werkzeuge akzeptieren ein hochgeladenes Bild als Stil- oder Motiv-Vorlage. Praktisch, um Farbwelt oder Komposition zu übernehmen – aber lade nur Bilder hoch, die du verwenden darfst (siehe Rechts-Kapitel)."),
 ('merk', "<b>Merksatz:</b> Seed notieren, gezielt ändern, Negativ-Prompt pflegen – das ist der Unterschied zwischen Probieren und Arbeiten."),
]),
]

PAGES += [
("Kapitel 4 · Stile", "Acht Stile mit Beispiel-Prompts (Teil 1)", "Zum Kopieren und Anpassen – [Klammern] ersetzen.", [
 ('h3', "1. Fotorealismus"),
 ('p', "<i>„[Motiv], professionelle Fotografie, natürliche Hauttöne, weiches Fensterlicht, 85-mm-Objektiv, geringe Tiefenschärfe, hochdetailliert“</i>"),
 ('h3', "2. Redaktions-Illustration"),
 ('p', "<i>„[Motiv], moderne Editorial-Illustration, klare Formen, limitierte Farbpalette, feine Körnung, Magazin-Stil“</i>"),
 ('h3', "3. Aquarell"),
 ('p', "<i>„[Motiv], zartes Aquarell, sichtbare Papierstruktur, weiche Farbverläufe, helle, luftige Stimmung“</i>"),
 ('h3', "4. 3D-Render"),
 ('p', "<i>„[Motiv], hochwertiger 3D-Render, weiches Studio-Lighting, glatte Materialien, subtile Reflexionen, Produktvisualisierung“</i>"),
 ('merk', "<b>Merksatz:</b> Der Stil-Begriff ist der stärkste Hebel im ganzen Prompt. Wechsle zuerst ihn, dann den Rest."),
]),

("Kapitel 4 · Stile", "Acht Stile mit Beispiel-Prompts (Teil 2)", "", [
 ('h3', "5. Pixel-Art"),
 ('p', "<i>„[Motiv], Pixel-Art im Stil klassischer 16-Bit-Spiele, klare Farbblöcke, limited palette, sprite-artig“</i>"),
 ('h3', "6. Comic / Graphic Novel"),
 ('p', "<i>„[Motiv], Comic-Stil, kräftige Konturen, Halftone-Schattierungen, dynamische Perspektive, Sprechblase leer lassen“</i>"),
 ('h3', "7. Produktfoto / Studio"),
 ('p', "<i>„[Produkt], professionelles Produktfoto, nahtloser weißer Hintergrund, weiche Schatten, Studioblitz, Werbefotografie“</i>"),
 ('h3', "8. Cinematic Filmstill"),
 ('p', "<i>„[Szene], Filmstill aus einem Kino-Drama, anamorphes Format, filmische Farbkorrektur, atmosphärischer Nebel, Teal-and-Orange-Look“</i>"),
 ('warn', "<b>Stil-Imitation lebender Künstler:</b> Prompts wie „im Stil von [bekannter Künstler]“ sind rechtlich und ethisch heikel. Mehr dazu im Rechts-Kapitel – Stile allgemein beschreiben („Art-déco-Plakat“, „Renaissance-Ölmalerei“) ist der sauberere Weg."),
]),

("Kapitel 5 · Praxis", "Der Workflow: von der Idee zum fertigen Bild", "Sechs Schritte, die immer funktionieren.", [
 ('steps', ["<b>Skizziere in einem Satz, was du willst.</b> Motiv, Stimmung, Verwendung (Social Media? Druck? Präsentation?).",
            "<b>Schreibe den Prompt nach der Anatomie</b> (Motiv → Stil → Licht → Perspektive → Details) und lege das Seitenverhältnis fest.",
            "<b>Erzeuge mehrere Varianten</b> und bewerte sie gegen deine Skizze aus Schritt 1 – nicht gegen ein Fantasieideal.",
            "<b>Verfeinere gezielt:</b> nur eine Angabe pro Durchlauf ändern (oder im Dialog korrigieren: „Hintergrund schlichter“).",
            "<b>Finale Version hochskalieren</b> und in der höchsten Auflösung speichern.",
            "<b>Kennzeichnen und Rechte prüfen,</b> bevor du das Bild veröffentlichst (Checkliste im Rechts-Kapitel)."]),
 ('merk', "<b>Merksatz:</b> Gute KI-Bilder entstehen selten im ersten Versuch – aber fast immer bis zum fünften, wenn du gezielt änderst statt neu zu würfeln."),
]),

("Kapitel 5 · Praxis", "Die acht häufigsten Anfängerfehler", "", [
 ('ul', ["<b>Zu vage Prompts:</b> „schönes Bild von einer Stadt“ würfelt. Nenne Motiv, Stil, Licht.",
         "<b>Keywords statt Sätze:</b> Komma-Wortsalat aus Tags funktioniert bei manchen Modellen, klare Sätze funktionieren überall.",
         "<b>Zu viele Motive auf einmal:</b> Ein Held pro Bild. „Drache UND Ritter UND Burg UND Schiff“ wird chaotisch.",
         "<b>Text im Bild erwarten:</b> Lange Schriftzüge gelingen selten fehlerfrei. Text lieber nachträglich im Grafikprogramm setzen.",
         "<b>Erstes Ergebnis nehmen:</b> Immer mehrere Varianten erzeugen und vergleichen.",
         "<b>Falsches Seitenverhältnis:</b> erst quer erzeugen, dann hochkant zuschneiden – verdirbt Komposition und Auflösung.",
         "<b>Widersprüche im Prompt:</b> „minimalistisch, aber mit vielen Details“ – das Modell versucht beides und liefert nichts davon sauber.",
         "<b>Rechte ignorieren:</b> Personen, Marken und fremde Kunst im Bild sind kein technisches, sondern ein rechtliches Problem."]),
 ('merk', "<b>Merksatz:</b> Wenn das Bild nicht stimmt, ist fast immer der Prompt unklar – nicht das Modell schlecht."),
]),

("Kapitel 6 · Recht", "Urheberrecht: Wem gehört ein KI-Bild?", "Die ehrliche Antwort: Es kommt darauf an – und hier ist der aktuelle Stand.", [
 ('p', "Das deutsche Urheberrecht schützt „persönliche geistige Schöpfungen“ (§ 2 Abs. 2 UrhG). Nach herrschender Auffassung ist ein Bild, das vollständig von einer KI erzeugt wurde, keine solche Schöpfung – und damit <b>nicht urheberrechtlich geschützt</b>. Das heißt: Andere dürfen dein KI-Bild grundsätzlich kopieren, ohne dich zu fragen. Die Rechtsprechung zu diesem Feld entwickelt sich noch; verbindliche höchstrichterliche Entscheidungen aus Deutschland stehen aus."),
 ('p', "<b>Was du stattdessen hast: die Regeln des Werkzeugs.</b> In den Nutzungsbedingungen regelt jeder Anbieter, was du mit den Bildern darfst – etwa ob eine kommerzielle Nutzung erlaubt ist und ob sie an ein bezahltes Abo gebunden ist. Diese Bedingungen sind der eigentliche Drehpunkt, nicht das Urheberrecht."),
 ('warn', "<b>Wichtig:</b> Dieser Guide ist keine Rechtsberatung. Für konkrete Fälle – erst recht bei kommerzieller Nutzung, Kundenprojekten oder Abmahnungen – frag eine Fachanwältin oder einen Fachanwalt."),
 ('merk', "<b>Merksatz:</b> Dein „Eigentum“ am KI-Bild kommt aus den AGB des Anbieters, nicht aus dem Urheberrecht. Lies sie, bevor du mit den Bildern Geld verdienst."),
]),

("Kapitel 6 · Recht", "Kennzeichnungspflicht: was der EU AI Act verlangt", "", [
 ('p', "Der EU AI Act (Verordnung (EU) 2024/1689) bringt erstmals verbindliche Transparenz-Regeln für KI-Inhalte. Zwei Pflichten aus Artikel 50 sind für dich relevant; sie gelten seit dem 2. August 2026:"),
 ('ul', ["<b>Maschinenlesbare Kennzeichnung (Art. 50 Abs. 2):</b> Anbieter von KI-Systemen müssen dafür sorgen, dass künstlich erzeugte Inhalte als solche maschinell erkennbar ausgezeichnet sind. Das übernehmen die Werkzeuge selbst – viele schreiben entsprechende Metadaten ins Bild.",
         "<b>Sichtbare Kennzeichnung von Deepfakes (Art. 50 Abs. 4):</b> Wer ein KI-System nutzt, um Deepfakes zu erzeugen – also täuschend echte Bild- oder Toninhalte von Personen oder Ereignissen – und sie veröffentlicht, muss sichtbar offenlegen, dass der Inhalt künstlich erzeugt wurde."]),
 ('p', "<b>Praxis für dich:</b> Auch wo keine Pflicht greift, ist die sichtbare Kennzeichnung („KI-generiert“) der faire Standard – genau so, wie dieses Magazin es auf seinen Seiten handhabt. Sie schützt dich vor dem Vorwurf der Täuschung und stärkt das Vertrauen in deine Inhalte."),
 ('merk', "<b>Merksatz:</b> Bei täuschend echten Darstellungen ist die Kennzeichnung Pflicht, bei allem anderen gelebte Ehrlichkeit. Markiere KI-Bilder immer."),
]),

("Kapitel 6 · Recht", "Personen, Marken und fremde Kunst", "Drei rote Linien, die du nicht überschreitest.", [
 ('h3', "Reale Personen (Persönlichkeitsrecht)"),
 ('p', "Nach § 22 KUG dürfen Bildnisse einer lebenden Person grundsätzlich nur mit deren Einwilligung verbreitet oder öffentlich gezeigt werden. Ein KI-Bild einer erkennbaren realen Person ist ein solches Bildnis – egal ob Fotostil oder Zeichnung. Erst recht gilt: Keine Deepfakes von Personen ohne deren klare Einwilligung."),
 ('h3', "Marken und Logos"),
 ('p', "Marken, Logos und geschützte Figuren (etwa Film- oder Game-Charaktere) in erzeugten Bildern können Marken- und Urheberrecht verletzen – besonders bei kommerzieller Nutzung. Für private Experimente ist das Risiko klein, für Veröffentlichung und Werbung groß."),
 ('h3', "Fremde Kunst als Vorlage"),
 ('p', "Hochgeladene Referenzbilder und „im Stil von [Name]“-Prompts berühren die Rechte der Schaffenden. Nutze nur Vorlagen, für die du Rechte hast, und beschreibe Stile allgemein statt namentlich."),
 ('merk', "<b>Merksatz:</b> Erkennbare Personen nur mit Einwilligung, Marken nur mit Erlaubnis, fremde Kunst nur mit Rechten – im Zweifel frei erfinden statt nachbauen."),
]),

("Kapitel 6 · Recht", "Checkliste vor dem Veröffentlichen", "Sechs Fragen – erst wenn alle geklärt sind, geht das Bild raus.", [
 ('ul', ["<b>□ Kennzeichnung:</b> Ist das Bild als KI-generiert markiert – sichtbar, und zusätzlich in den Metadaten, wenn das Werkzeug sie schreibt?",
         "<b>□ Personen:</b> Ist keine erkennbare reale Person abgebildet – oder liegt ihre Einwilligung vor?",
         "<b>□ Marken und Figuren:</b> Keine Logos, Marken oder geschützten Charaktere im Bild?",
         "<b>□ Täuschung:</b> Kann das Bild als echtes Foto eines realen Ereignisses missverstanden werden? Dann ist Kennzeichnung Pflicht (Art. 50 AI Act).",
         "<b>□ Anbieter-Regeln:</b> Erlauben die Nutzungsbedingungen des Werkzeugs diese Verwendung (privat / kommerziell)?",
         "<b>□ Kontext:</b> Steht klar, dass es ein KI-Bild ist – auch dort, wo es geteilt wird (Bildunterschrift, Alt-Text)?"]),
 ('warn', "<b>Erinnerung:</b> Diese Checkliste ersetzt keine Rechtsberatung, sie ist der gesunde Mindeststandard für Hobby-Veröffentlichungen."),
]),

("Anhang", "Zwölf Prompts zum Kopieren und Ausprobieren", "", [
 ('ul', ["<i>„Ein kleiner Igel in einem herbstlichen Laubhaufen, Aquarell, warmes Nachmittagslicht, Nahaufnahme, weiche Farben“</i>",
         "<i>„Futuristische Bibliothek mit schwebenden Büchern, Redaktions-Illustration, blau-goldene Farbpalette, klare Formen“</i>",
         "<i>„Eine Tasse Kaffee auf einem Holztisch am Fenster, professionelle Fotografie, Morgenlicht, geringe Tiefenschärfe“</i>",
         "<i>„Retro-Rennwagen in einer Neon-glitzernden Stadt bei Nacht, Cinematic Filmstill, anamorphes Format, Regen“</i>",
         "<i>„Ein Papierdrache über einer Berglandschaft, 3D-Render, weiches Studio-Lighting, subtile Reflexionen“</i>",
         "<i>„Marktplatz einer mittelalterlichen Stadt, Pixel-Art, 16-Bit-Stil, limited palette, Abendstimmung“</i>",
         "<i>„Portrait einer alten Fischerin mit wettergegerbtem Gesicht, Fotografie, dramatisches Seitenlicht, 85-mm-Objektiv“</i>",
         "<i>„Ein Baumhaus im Nebelwald, Comic-Stil, kräftige Konturen, Halftone-Schattierungen, mystische Stimmung“</i>",
         "<i>„Minimalistisches Poster: eine einzelne gelbe Sonnenblume auf dunkelblauem Grund, flache Illustration, viel Negativraum“</i>",
         "<i>„Nordlichter über einem verschneiten Fjord, stimmungsvolle Landschaftsfotografie, Langzeitbelichtung, Weitwinkel“</i>",
         "<i>„Handgemachte Keramiktasse auf Leinen, professionelles Produktfoto, weiche Schatten, heller Hintergrund“</i>",
         "<i>„Ein Roboter, der einer Pflanze Wasser gibt, warme Editorial-Illustration, sanfte Farben, freundliche Stimmung“</i>"]),
 ('merk', "<b>Merksatz:</b> Nimm einen Prompt, ersetze das Motiv durch deins, ändere eine Stil-Angabe – und du hast deinen ersten eigenen Prompt."),
]),

("Quellen", "Quellen & weiterführende Links", "Primärquellen – zum Nachlesen und Prüfen.", [
 ('h3', "Recht"),
 ('ul', ["EU AI Act, Verordnung (EU) 2024/1689, Art. 50 (Transparenzpflichten): <a href=\"https://eur-lex.europa.eu/eli/reg/2024/1689/oj\">eur-lex.europa.eu/eli/reg/2024/1689/oj</a>",
         "Deutsches Urheberrechtsgesetz, § 2 (geschützte Werke): <a href=\"https://www.gesetze-im-internet.de/urhg/__2.html\">gesetze-im-internet.de/urhg/__2.html</a>",
         "Kunsturhebergesetz, § 22 (Recht am eigenen Bild): <a href=\"https://www.gesetze-im-internet.de/kunsturhg/__22.html\">gesetze-im-internet.de/kunsturhg/__22.html</a>",
         "Europäische Kommission zum AI Act (Überblick): <a href=\"https://digital-strategy.ec.europa.eu/de/policies/regulatory-framework-ai\">digital-strategy.ec.europa.eu/de/policies/regulatory-framework-ai</a>"]),
 ('h3', "Werkzeuge (Anbieterseiten, dort gelten Preise und Nutzungsbedingungen)"),
 ('ul', ["ChatGPT (OpenAI): <a href=\"https://chatgpt.com/\">chatgpt.com</a>",
         "Gemini (Google): <a href=\"https://gemini.google.com/\">gemini.google.com</a>",
         "Microsoft Designer: <a href=\"https://designer.microsoft.com/\">designer.microsoft.com</a>",
         "Adobe Firefly: <a href=\"https://www.adobe.com/products/firefly.html\">adobe.com/products/firefly.html</a>",
         "Midjourney: <a href=\"https://www.midjourney.com/\">midjourney.com</a>",
         "Ideogram: <a href=\"https://ideogram.ai/\">ideogram.ai</a>",
         "Stable Diffusion (Stability AI): <a href=\"https://stability.ai/\">stability.ai</a>",
         "ComfyUI (lokale Oberfläche, Open Source): <a href=\"https://github.com/comfyanonymous/ComfyUI\">github.com/comfyanonymous/ComfyUI</a>"]),
 ('p', "Alle Links abgerufen am 5. Dezember 2026. Die Verantwortung für Inhalte externer Seiten liegt bei deren Betreibern."),
]),
]
