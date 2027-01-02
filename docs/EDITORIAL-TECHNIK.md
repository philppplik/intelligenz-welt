# Intelligenz Technik: Redaktion und Pipeline

Intelligenz Technik ist die ComputerWissen-Sparte von Intelligenz Welt („ein Teil von Intelligenz Welt“). Ziel: eigene Entität ohne „Welt“ im Titel, damit Suchanfragen zu Windows, Handy, Sicherheit und Heimnetz nicht gegen welt.de laufen.

## Rubriken und Sections

Artikel liegen wie bisher als JSON in `content/articles/<slug>.json` plus Hero in `content/images/<slug>.jpg` (1600x900, optional `<slug>-800.jpg`, je höchstens 350 KB). Die Section entscheidet über Marke und URL:

| Section | Rubrik | URL |
| --- | --- | --- |
| `technik-betriebssysteme` | Betriebssysteme | `/technik/betriebssysteme/<slug>/` |
| `technik-software-office` | Software und Office | `/technik/software-office/<slug>/` |
| `technik-sicherheit-datenschutz` | Sicherheit und Datenschutz | `/technik/sicherheit-datenschutz/<slug>/` |
| `technik-smartphones-tablets` | Smartphones und Tablets | `/technik/smartphones-tablets/<slug>/` |
| `technik-hardware-heimnetz` | Hardware und Heimnetz | `/technik/hardware-heimnetz/<slug>/` |

Hub: `/technik/`, Rubrik-Hubs `/technik/<rubrik>/`, Feeds `/technik/feed.xml` und `/technik/<rubrik>/feed.xml`, Pressekits `/presse/intelligenz-welt/` und `/presse/intelligenz-technik/`. Renderer: `tools/articles.py` (Artikel, Schema, Sitemap, News-Sitemap, Feed) und `tools/iw_technik.py` (Hubs, Feeds, Presse).

## SEO und AEO

- Titel: Hauptkeyword und Nutzen zuerst, Marke hinten als „Intelligenz Technik“, nie „Intelligenz Welt“ im Technik-Titel.
- Eine klare Suchintention pro Artikel. Gleiche Intention in 90 Tagen nur als Update oder mit echtem Neuigkeitswert, sonst Thema verwerfen. Dedup gegen alle IW- und Technik-Artikel vor Themenwahl.
- Kurzantwort am Anfang, Kernaussagen, nummerierte Schritte bei Anleitungen, Tabelle bei Vergleichen, FAQ mit echten Folgefragen, Quellen mit Primärquelle und Zugriffsdatum, Stand sichtbar.
- Interne Links: auf Rubrik-Hub und passende Geschwisterartikel, bei KI-Bezug zurück auf Intelligenz Welt. Nur existierende Slugs verlinken.
- Kaufberatung nur mit Methodik: getestet, Datenblattvergleich oder Preisstand mit Datum. Keine erfundenen Preise oder Tests, Affiliate nur gekennzeichnet.
- Sicherheitswarnungen nur mit belegter Quelle, keine Panikmache, konkrete Schutzschritte.
- Keine Politik, keine Anlageberatung, echte Umlaute, keine langen Striche.
- Bilder: Motiv aus dem Thema, kein Schreibtisch-Default in Folgeartikeln, KI-Bilder gekennzeichnet, Credit „Intelligenz Technik (KI-generiert)“.

## Tägliche Linie

Acht Artikel am Tag um 7, 9, 11, 13, 15, 17, 19 und 21 Uhr (Europe/Berlin), Übersicht 21:45 Uhr. Rubrik-Rotation: 07 Sicherheit, 09 Betriebssysteme, 11 Smartphones, 13 Software und Office, 15 Hardware und Heimnetz, 17 Rotation Betriebssysteme oder Software, 19 Rotation Smartphones, Sicherheit oder Heimnetz, 21 Evergreen oder Update.

Veröffentlichung nur per Pull Request, Merge nur bei grünem Check, danach Live-URL, Technik-Feed und Sitemap prüfen. Bei abgelaufener GitHub-Session bleibt das Paket wartend und wird nur in der Tagesübersicht gebündelt gemeldet.
