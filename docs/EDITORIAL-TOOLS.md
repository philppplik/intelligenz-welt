# Intelligenz Tools: Redaktion und Pipeline

Intelligenz Tools ist die KI-Tool-Sparte von Intelligenz Welt („von Intelligenz Welt“). Ziel: Topical Authority über Nischen und Long-Tail-Keywords (Vergleiche, Alternativen, kostenlose Tools) statt generischer News gegen welt.de.

## Rubriken und Sections

Artikel als JSON in `content/articles/<slug>.json` plus Hero in `content/images/<slug>.jpg` (1600x900 und 800x450, je höchstens 350 KB). Die Section entscheidet über Marke und URL:

| Section | Rubrik | URL |
| --- | --- | --- |
| `tools-chatbots-text` | Chatbots und Text | `/tools/chatbots-text/<slug>/` |
| `tools-bild-design` | Bild und Design | `/tools/bild-design/<slug>/` |
| `tools-video-audio` | Video und Audio | `/tools/video-audio/<slug>/` |
| `tools-arbeit-produktivitaet` | Arbeit und Produktivität | `/tools/arbeit-produktivitaet/<slug>/` |
| `tools-code-web` | Code und Web | `/tools/code-web/<slug>/` |
| `tools-kostenlos-open-source` | Kostenlos und Open Source | `/tools/kostenlos-open-source/<slug>/` |

Hub: `/tools/`, Rubrik-Hubs `/tools/<rubrik>/`, Feeds `/tools/feed.xml` und `/tools/<rubrik>/feed.xml`, Tool-Verzeichnis `/tools/verzeichnis/`, Pressekit `/presse/intelligenz-tools/`. Pillar-Ratgeber als JSON in `content/tools-pillars/`, Bilder in `content/images/tools-pillars/`. Renderer: `tools/articles.py` und `tools/iw_tools.py`.

Bestehende Artikel mit Section `tools` bleiben unter `/artikel/<slug>/`, keine URL-Umzüge ohne Redirect-Plan.

## SEO und AEO

- Titel: Hauptkeyword und Nutzen zuerst, Marke hinten als „Intelligenz Tools“, nie „Intelligenz Welt“ im Tools-Titel. Problemlöser statt Breaking News.
- Eine klare Suchintention pro Artikel. Gleiche Intention in 90 Tagen nur als Update oder mit echtem Neuigkeitswert, sonst Thema verwerfen. Dedup gegen alle IW-, Technik- und Tools-Artikel vor Themenwahl.
- Kurzantwort am Anfang, Kernaussagen, Tabelle bei Vergleichen, FAQ mit echten Folgefragen, Quellen mit Primärquelle und Zugriffsdatum, Preisstand sichtbar.
- Preise und Gratis-Limits nur mit Quelle und Stand, Herstellerangaben als solche markieren. Keine erfundenen Tests oder Preise. Eigene Tests nur mit Methode.
- Interne Links: auf Rubrik-Hub, passenden Pillar und Porträt, bei News-Bezug zurück auf Intelligenz Welt. Jede IW-News über ein Tool verlinkt auf den passenden Tools-Hub oder Pillar.
- Affiliate nur gekennzeichnet und nur nach ausdrücklichem Go. Bis dahin keine Affiliate-Links.
- Keine Politik, keine Anlageberatung, echte Umlaute, keine langen Striche.
- Bilder: eigenes Cover pro Artikel, Motiv aus dem Thema, kein Schreibtisch-Default in Folgeartikeln, KI-Bilder gekennzeichnet, Credit „Intelligenz Tools (KI-generiert)“.

## Tägliche Linie (Vorschlag, erst nach Go aktiv)

4 Artikel pro Tag plus Pillar-Pflege: 08:00 Chatbots und Text, 12:00 Bild/Video/Audio im Wechsel, 16:00 Arbeit/Code im Wechsel, 20:00 Evergreen oder Pillar-Update. Übersicht gebündelt abends. Veröffentlichung nur per Pull Request, Merge nur bei grünem Check, wo Checks konfiguriert sind; ohne konfigurierte Checks ausdrücklich so berichten. Bei abgelaufener GitHub-Session Paket wartend liegen lassen und gebündelt in der Übersicht melden.

## Messung

Nach 14 und 30 Tagen: Indexierung, Impressionen und Klicks pro Rubrik, Suchanfragen ohne Welt-Bezug, sichtbare Zitate in KI-Antworten, interne Klicks zwischen Tools und Intelligenz Welt, Anteil Updates gegenüber Duplikaten.
