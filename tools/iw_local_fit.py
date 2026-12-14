"""Render the static IW local model memory estimator."""
from html import escape
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import shutil

PATH = '/werkzeuge/lokale-ki-rechner/'
TITLE = 'Welche KI läuft lokal? RAM- und VRAM-Rechner'
DESC = 'Schätze den freien RAM oder VRAM für lokale KI-Modelle. Vergleiche Ollama-Pakete nach Kontext, Reserve und Downloadgröße, ohne Geräte-Scan.'
CSS = '''
.lfit{max-width:880px;margin:0 auto;padding:28px 0 50px}.lfit h1{font-size:clamp(30px,6vw,52px);line-height:1.13;letter-spacing:-.035em;margin:0 0 13px}
.lfit .eyebrow{color:var(--ac);font-size:13px;font-weight:750;text-transform:uppercase;letter-spacing:.08em}.lfit .lead-in{color:var(--mut);font-size:18px;max-width:630px}
.lfit-box{border:1px solid var(--line);border-radius:16px;background:var(--soft);padding:clamp(14px,3vw,24px);margin:24px 0}.lfit-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.lfit-grid label{font-weight:650;min-width:0}.lfit :is(select,input,button){display:block;font:inherit;border:1px solid var(--line);border-radius:8px;padding:8px 10px;min-height:44px;width:100%;margin-top:4px;color:var(--fg);background:var(--bg)}
.lfit button{color:#fff;background:var(--acd);width:auto;cursor:pointer;font-weight:700;margin-top:12px}.lfit button:focus-visible,.lfit a:focus-visible{outline:3px solid var(--ac);outline-offset:3px}
.lfit-info{font-size:14px;color:var(--mut);margin:10px 0}.lfit a{text-decoration:underline;text-underline-offset:.15em}
#local-fit-results ul{padding:0;list-style:none;margin-bottom:0}
#local-fit-results li{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:8px 16px;padding:12px 0;border-top:1px solid var(--line)}
.lfit-model>a{font-weight:750}.lfit :is(small,#local-fit-summary){color:var(--mut)}.lfit-model,.lfit-metrics{min-width:0;overflow-wrap:anywhere}.lfit-model small,.lfit-metrics small{display:block}
.lfit-metrics strong{margin-right:8px}.lfit-status{border-left:3px solid var(--line);padding-left:7px}.lfit-room{border-color:#2a9e76}.lfit-tight{border-color:#bb8124}.lfit-short{border-color:#d26b70}
.lfit button[type=reset]{background:var(--bg);color:var(--fg)}.lfit-actions{display:flex;gap:10px;flex-wrap:wrap}.lfit label small{display:block;font-weight:400;margin-top:3px}
.lfit details{margin:20px 0;padding:12px 0;border-block:1px solid var(--line)}.lfit summary{font-weight:750;cursor:pointer}.lfit details li{margin:.6em 0;overflow-wrap:anywhere}
@media(max-width:680px){.lfit-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:480px){.lfit-grid,#local-fit-results li{grid-template-columns:minmax(0,1fr)}}
'''
BODY = '''<main class="w"><article class="lfit"><p class="eyebrow">IW-Werkzeug · Lokale KI</p>
<h1>Welche KI läuft lokal?</h1><p class="lead-in">Vergleiche lokale Modellpakete anhand deines freien RAM oder VRAM. Du siehst, welche Pakete nach der Schätzung Spielraum lassen und bei welchen es knapp wird.</p>
<div class="lfit-box"><h2>Deinen Speicher prüfen</h2><form id="local-fit" autocomplete="off" hidden>
<div class="lfit-grid"><label>Speichertyp<select name="mode"><option value="ram">RAM (CPU)</option><option value="vram">VRAM (GPU)</option><option value="shared">Gemeinsam genutzter Speicher</option></select></label>
<label>Freier Speicher (GiB)<input name="memory" type="number" min="1" max="2048" step="0.25" required value="8"></label>
<label>Kontext<select name="context"><option value="2048">2.048 Tokens</option><option value="4096" selected>4.096 Tokens</option><option value="8192">8.192 Tokens</option><option value="16384">16.384 Tokens</option><option value="32000">32.000 Tokens</option></select></label>
<label>Zusätzliche Reserve (GiB)<input name="reserve" type="number" min="0" max="2048" step="0.25" required value="0"><small>Wird vom freien Speicher abgezogen.</small></label>
<label>Freier Plattenplatz (GB)<input name="disk" type="number" min="0" max="100000" step="any" placeholder="optional"><small>Separater Check für den Download.</small></label>
<label>Ergebnisse<select name="filter"><option value="room">Nur mit Puffer</option><option value="usable" selected>Mit Puffer oder knapp</option><option value="all">Alle Pakete</option></select></label>
<label>Modell oder Tag suchen<input type="search" name="query" placeholder="z. B. Gemma oder Coder" maxlength="90"></label></div>
<p id="local-fit-guidance" class="lfit-info"></p><div class="lfit-actions"><button type="submit">Speicherbedarf schätzen</button><button type="reset">Zurücksetzen</button></div></form>
<noscript><p>Für die interaktive Schätzung ist JavaScript nötig. Die Paketdaten stehen unten.</p></noscript>
<p id="local-fit-summary" role="status" aria-atomic="true"></p><div id="local-fit-results"></div></div>
<h2>Was die Schätzung aussagt</h2><p>Trag den tatsächlich <strong>freien</strong> Speicher ein, nicht die Größe im Datenblatt. Wir rechnen die gerundete Paketgröße von GB in GiB um und schlagen einen groben Puffer für Laufzeit und Kontext auf. „Puffer vorhanden“ bedeutet, dass dein nutzbarer Speicher die obere Schätzung erreicht. Es ist kein Gerätetest und keine Garantie. Gerade bei langen Kontexten hängt der echte Bedarf stark von Modell und Laufzeit ab.</p>
<p>Die Schätzung gilt für Text, ein Modell und eine Anfrage zugleich. Sie prüft keine Treiber, Geschwindigkeit, Bildverarbeitung oder Aufteilung auf CPU und GPU. Der Plattencheck vergleicht nur mit der gerundeten Downloadgröße; bereits vorhandene Dateien und temporärer Platz sind nicht berücksichtigt. Der Rechner scannt nichts und speichert oder überträgt keine Eingaben.</p>
<details><summary>Geprüfte Ollama-Pakete und Originalquellen (__COUNT__)</summary><p>Stand: __DATE__. Kontext und Eingaben laut Ollama-Katalog, keine Aussage über den praktisch nutzbaren Kontext auf deinem Gerät. Andere Tags können abweichen.</p><ul>__SOURCES__</ul></details>
<p class="lfit-info"><a href="https://docs.ollama.com/context-length">Ollama: Kontext und Speicher</a> · <a href="https://docs.ollama.com/faq">Ollama: Hinweise zu RAM und VRAM</a></p>
</article></main><script id="local-fit-catalog" type="application/json">__CATALOG__</script><script defer src="/assets/local-ki-fit.js"></script>'''


def render_body(catalog):
    def source_line(model):
        size = format(model['gb'], 'g').replace('.', ',')
        inputs = 'Text und Bild' if model['vision'] else 'nur Text'
        return (f'<li><a href="{escape(model["url"])}">{escape(model["tag"])}</a>: '
                f'{size} GB, {escape(model["fmt"])}, {escape(model["maxContext"])} Kontext, {inputs}</li>')
    items = catalog['packages']
    return (BODY.replace('__COUNT__', str(len(items)))
            .replace('__DATE__', date.fromisoformat(catalog['checked']).strftime('%d.%m.%Y'))
            .replace('__SOURCES__', ''.join(map(source_line, items)))
            .replace('__CATALOG__', json.dumps(catalog, ensure_ascii=True).replace('<', r'\u003c')))


def emit(page,out,base):
    assets=Path(out)/'assets';assets.mkdir(exist_ok=True)
    script = Path(__file__).parent/'local_fit/fit.js'
    script_version = sha256(script.read_bytes()).hexdigest()[:12]
    css_version = sha256(CSS.encode()).hexdigest()[:12]
    shutil.copyfile(script, assets/'local-ki-fit.js')
    (assets/'local-ki-fit.css').write_text(CSS,encoding='utf-8')
    catalog=json.loads((Path(__file__).parent/'local_fit/catalog.json').read_text(encoding='utf-8'))
    url=page(PATH,TITLE+' | Intelligenz Welt',DESC,render_body(catalog).replace('/assets/local-ki-fit.js', '/assets/local-ki-fit.js?v=' + script_version),
        {'@context':'https://schema.org','@type':'WebApplication','name':TITLE,'url':base+PATH,'applicationCategory':'UtilitiesApplication','inLanguage':'de','description':DESC})
    f=Path(out)/PATH.strip('/')/'index.html';f.write_text(f.read_text().replace('</head>',f'<link rel="stylesheet" href="/assets/local-ki-fit.css?v={css_version}"></head>',1),encoding='utf-8')
    return url
