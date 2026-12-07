# IW: KI-Labor, Rubriken und KI-Wissen

GitHub Pages liefert weiterhin statisches HTML aus. `site/build.py` baut Neuigkeiten, bestehende Artikel und Porträts wie bisher und ergänzt danach das KI-Labor. Kein Key wird in diesen Build eingebunden.

| Pfad | Suchintention | Aufgabe |
| --- | --- | --- |
| /ki-chat/ | KI-Chat kostenlos ausprobieren, auf Deutsch | Kurze, klar gekennzeichnete Beispiele; keine echte Modellantwort |
| /rubriken/ | KI-News nach Thema | Kuratierte Themen-Gruppierung aus vorhandenen Artikeln |
| /wissen/ | KI verstehen | Einstieg zu eigenständigen Ratgebern |
| /wissen/kostenlose-ki-tools/ | Kostenlose KI-Tools | Wahl anhand von Aufgabe, Limits und Quellen |
| /wissen/openrouter/ | OpenRouter erklärt, Limits, Datenschutz | Datenweg und Betrieb der API |
| /wissen/ki-lokal/ | KI lokal nutzen, Ollama | Anleitungen und Grenzen mit Geräte-Check |

URL-Signale: reguläre HTML-Links, jeweils eigener Canonical, Sitemap, lokaler Suchindex, Breadcrumbs; keine Tool-Ausgaben als Indexseiten. Keine Keyword-Volumina oder Ranking-Versprechen. Kategorie-Matching ist redaktionell nachvollziehbar und nutzt Artikelabschnitt, Überschrift, Vorspann und vorhandene Tags. Bestehende URLs, RSS-IDs und Nachrichten-Sitemap bleiben unverändert.

Nächste redaktionelle Tests: gleicher Prompt bei drei Chat-Alternativen, ein eigener Auflösungs-/Lizenzvergleich für Bildgeneratoren, Offline-Check auf je einem Windows-ARM- und Intel-Mac-Gerät. Search Console nach tatsächlichem Deploy: URL-Prüfung, Sitemap, vier Wochen Baseline je Zielseite und Suchcluster, Impressionen/Klicks/CTR getrennt vom späteren Nutzungsreport. Keine Erfassung von Besuchereingaben. Mehr zu Indexierung und KI-Suche in [Googles Leitfaden](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide).

Der getrennte, im Standard ausgeschaltete Serverentwurf steht unter `services/iw-free-ai/`. Kein Staging- oder Produktionssystem hat Zugangsdaten erhalten.

## Ausbau: Themenseiten und Vorlagen

Das Wissensverzeichnis enthält jetzt zehn Ratgeber. Die sieben weiteren Suchintentionen: ChatGPT-Alternativen vergleichen, KI-Prompts schreiben, KI-Bilder erstellen, Agenten verstehen, mit KI recherchieren, API-Kosten berechnen und KI im Büro einsetzen. Drei eigenständige Landingpages unter `/werkzeuge/` verlinken auf die jeweils passende Aufgabe und einen Ratgeber. Der vorherige Anbieter-Ratgeber verweist mit Noindex, Canonical und HTML-Weiterleitung auf den anbieterneutralen KI-API-Ratgeber; dieses Verhalten ist auf GitHub Pages kein HTTP-301.

Die geschützte Vorschau erscheint nur mit explizit aktiviertem App-Origin in `preview.json`. Dort niemals Schlüssel oder Zugangscodes eintragen. Im heutigen Produktivbuild ist der Origin leer. Für getrennte lokale Tests ist `IW_FREE_AI_DEV_ORIGIN` mit einem Loopback-Port möglich. Die Demo bleibt ohne Vorschau unverändert nutzbar. Freitext wird bis zur überprüften Verarbeitung auf dem Backend und einer vollständigen Datenschutzerläuterung nicht freigeschaltet.
