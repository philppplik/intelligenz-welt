# IW KI-Labor: getrenntes Free-AI-Gateway

**Status: aus, nicht deployt; lokale Integration und Tests.** Das statische KI-Labor funktioniert unabhängig mit fest vorgegebenen Beispielen und sendet nichts. Ein Secret allein aktiviert kein Backend.

## Entwicklung

Benötigt Node.js 22+ und keine Pakete. `node --test server.test.mjs` führt lokale HTTP-Integrationstests mit einem simulierten OpenRouter aus. `node server.mjs` startet auf `127.0.0.1:8787` (optional: `PORT`), ohne Gateway-Konfiguration antwortet der API-Endpunkt mit `503`. Der Standalone-Server bindet bewusst **nur** lokal. Falls später nötig, leitet ein geprüfter Reverse Proxy ausschließlich `POST /api/free-ai` vom selben Origin weiter. Nicht öffentlich mit Testdaten-/Freigabeflags starten.

- Request: JSON `{"task":"erklaeren","text":"…"}`, mit exaktem Origin. Die validen Tasks sind `zusammenfassen`, `erklaeren`, `entwurf`. Max. 7.000 UTF-16-Codeeinheiten Eingabe und 32 KB Request; keine Verlaufseinträge, Bilder, Dateien, Tools oder frei gewählten Systemprompts.
- Response: `{"text":"…","model":"…:free"}` oder `{"error":"…"}`. Ausgabe immer als Text rendern, niemals als HTML, und nicht persistent speichern. Bei 429 / 503 ausdrücklich die lokale Demo anbieten; kein stiller Retry, Provider- oder Modellwechsel.
- Prozessgrenzen: 10 Upstream-Aufrufe pro Minute, 40 Aufrufe im rollierenden 24h-Fenster, 2 gleichzeitig, 18 Sekunden Upstream-Timeout. Die Grenzen starten bei Neustart neu, gelten nicht instanzübergreifend und schützen das Tageskontingent bei mehreren Replikaten nicht. Für Publikumsbetrieb sind eine gemeinsam wirksame Quote und ein datensparsamer Missbrauchsschutz eigene Freigabepunkte. Ein Origin-Header grenzt Browser ab, authentifiziert aber keine HTTP-Clients.
- Keine App-Promptlogs, Datenbank oder IP-basierten Limits. Reverse Proxy, Plattformlogs, Auftragsverarbeitung, Unterauftragsverarbeiter, rechtliche Grundlage und Transparenz sind davon **nicht** automatisch abgedeckt.

## Konfiguration, erst nach Prüfung

- `OPENROUTER_API_KEY`: eigener, beschränkter Schlüssel im **Secret-Store des Backend-Hosts**, nicht in Git, ZIP, HTML, Frontend-JavaScript, Browser-Speicher oder Chat. Falls dieses Backend später auf Wasmer läuft: App → Settings → Environment variables → Secret speichern und Redeploy. Der Key gehört nicht in eine statische IW-/Pages-App.
- `IW_FREE_AI_ORIGIN`: exakt der öffentliche HTTPS-Origin (ohne abschließenden Schrägstrich); für rein lokale Tests ist HTTP auf Loopback möglich.
- `IW_FREE_AI_ALLOWED_MODELS`: kommagetrennte, geprüfte explizite Modell-IDs mit `:free`; `IW_FREE_AI_MODEL`: exakt eine daraus. Keine Modellwahl durch Client, kein `openrouter/free`.
- `IW_FREE_AI_PROVIDER`: exakt ein vorab geprüfter Provider-/Endpoint-Slug (kein Fallback); der Proxy fordert keine Datensammlung, keine Retention gemäß ZDR-Filter, und Null-Preis-Caps für Eingabe, Ausgabe und Request an. Er akzeptiert nur den expliziten Modellnamen im Upstream-Ergebnis, im Zweifel zeigt er lokal nichts an. Keine konkrete Modell-Provider-Kombination ist derzeit live verifiziert; ein fehlendes Match wird abgewiesen.
- `IW_FREE_AI_ENABLED=true` **und** `IW_FREE_AI_PRIVACY_REVIEWED=true`: zwei bewusst nötige Startschalter, **keine rechtliche Freigabe an sich**. Konto-/Guardrail-Einstellungen für Safety-Retention zusätzlich prüfen/deaktivieren, Prompt-/Antwort-Logging ausschließen, echte Route und Abrechnung mit synthetischen Eingaben prüfen, dokumentierten Verantwortungsbereich und Datenschutzhinweise abklären. Das Free-Konto stellt keine EU-Routing-Zusage bereit; der Gateway-Host bleibt absichtlich der globale OpenRouter-Host, nicht eine ungeprüfte regionale Entsprechung. Für einen öffentlichen Service mit notwendiger EU-Verarbeitung die Anbieter-/Hostingfrage zuerst klären; bis dahin lokale Beispiele bzw. ein tatsächlich On-Device ausgeführtes Modell.

Quellen: [OpenRouter Pricing](https://openrouter.ai/pricing), [Provider Routing](https://openrouter.ai/docs/guides/routing/provider-selection), [ZDR und Safety Retention](https://openrouter.ai/docs/guides/features/zdr), [Wasmer-Secrets](https://docs.wasmer.io/edge/learn/secrets/).

