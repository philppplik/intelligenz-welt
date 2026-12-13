"""Render the static IW local model memory estimator."""
from html import escape
from pathlib import Path
import shutil

PATH = '/werkzeuge/lokale-ki-rechner/'
TITLE = 'Welche KI läuft lokal? RAM- und VRAM-Rechner'
DESC = 'Schätze den freien RAM oder VRAM für fünf lokale KI-Modellpakete. Mit Kontextlänge, Speicherreserve und Originalquellen, ohne Geräte-Scan.'
CSS = '''
.lfit{max-width:880px;margin:0 auto;padding:28px 0 50px}.lfit h1{font-size:clamp(30px,6vw,52px);line-height:1.13;letter-spacing:-.035em;margin:0 0 13px}
.lfit .eyebrow{color:var(--ac);font-size:13px;font-weight:750;text-transform:uppercase;letter-spacing:.08em}.lfit .lead-in{color:var(--mut);font-size:18px;max-width:630px}
.lfit-box{border:1px solid var(--line);border-radius:16px;background:var(--soft);padding:clamp(14px,3vw,24px);margin:24px 0}.lfit-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.lfit-grid label{font-weight:650;min-width:0}.lfit :is(select,input,button){display:block;font:inherit;border:1px solid var(--line);border-radius:8px;padding:8px 10px;min-height:44px;width:100%;margin-top:4px;color:var(--fg);background:var(--bg)}
.lfit button{color:#fff;background:var(--acd);width:auto;cursor:pointer;font-weight:700;margin-top:12px}.lfit button:focus-visible,.lfit a:focus-visible{outline:3px solid var(--ac);outline-offset:3px}
.lfit-info{font-size:14px;color:var(--mut);margin:10px 0}.lfit a{text-decoration:underline;text-underline-offset:.15em}
#local-fit-results ul{padding:0;list-style:none}#local-fit-results li{display:flex;justify-content:space-between;gap:6px 14px;flex-wrap:wrap;padding:9px 0;border-top:1px solid var(--line)}
@media(max-width:570px){.lfit-grid{grid-template-columns:minmax(0,1fr)}#local-fit-results li{display:block}#local-fit-results li span{display:block;color:var(--mut)}}
'''
BODY = '''<main class="w"><article class="lfit"><p class="eyebrow">IW-Werkzeug · Lokale KI</p>
<h1>Welche KI läuft lokal?</h1><p class="lead-in">Schätze, welche Modellpakete in deinen freien Arbeitsspeicher passen. Grobe Planungshilfe, kein Gerätetest. Der Rechner unterscheidet RAM, VRAM und gemeinsam genutzten Speicher.</p>
<div class="lfit-box"><h2>Deinen Speicher prüfen</h2><form id="local-fit" hidden>
<div class="lfit-grid"><label>Speichertyp<select name="mode"><option value="ram">RAM (CPU)</option><option value="vram">VRAM (GPU)</option><option value="shared">Gemeinsamer Speicher</option></select></label>
<label>Freie GiB<input name="memory" type="number" min="1" max="256" step="0.5" required value="8"></label>
<label>Kontext<select name="context"><option value="2048">2.048 Tokens</option><option value="4096" selected>4.096 Tokens</option><option value="8192">8.192 Tokens</option><option value="16384">16.384 Tokens</option></select></label></div>
<p id="local-fit-guidance" class="lfit-info"></p><button type="submit">Speicherbedarf schätzen</button></form>
<noscript><p>Für die interaktive Schätzung ist JavaScript nötig. Die offiziellen Paketgrößen stehen unten.</p></noscript><div id="local-fit-results" aria-live="polite" aria-atomic="true"></div></div>
<h2>Was diese Schätzung aussagt</h2><p>Trag den tatsächlich <strong>freien</strong> Speicher ein, nicht die Größe im Datenblatt. GiB sind eine andere Einheit als die dezimalen GB der Downloadgrößen. Wir rechnen Paketgrößen um und addieren einen groben, mit der Kontextlänge steigenden Puffer für Laufzeit und Zwischenspeicher. Das ist kein Messwert für ein bestimmtes Gerät.</p>
<p>Der Rechner betrachtet Text, eine Anfrage gleichzeitig und jeweils ein Modell. Er prüft weder Treiber, Geschwindigkeit, GPU-Unterstützung noch den freien Plattenplatz. Geteiltes Laden auf CPU und GPU, Bilder, mehrere Anfragen und lange Gespräche können anders ausfallen. Eingaben bleiben im Browser: kein Hardware-Scan, kein Upload.</p>
<h2>Geprüfte Modellpakete</h2><ul>
<li><a href="https://ollama.com/library/qwen3:4b">Qwen3 4B, Q4_K_M</a>: 2,5 GB</li>
<li><a href="https://ollama.com/library/gemma3:4b">Gemma 3 4B, Q4_K_M</a>: 3,4 GB</li>
<li><a href="https://ollama.com/library/qwen3.5:9b-q4_K_M">Qwen3.5 9B, Q4_K_M</a>: 6,6 GB</li>
<li><a href="https://ollama.com/library/gemma3:12b">Gemma 3 12B, Q4_K_M</a>: 8,2 GB</li>
<li><a href="https://ollama.com/library/gpt-oss:20b">GPT-OSS 20B, MXFP4</a>: 14 GB</li></ul>
<p class="lfit-info">Paketstand: 13.12.2026. Andere Tags oder Quantisierungen können abweichen. <a href="https://docs.ollama.com/context-length">Ollama: Kontext und Speicher</a> · <a href="https://docs.ollama.com/faq">Ollama: GPU- und RAM-Hinweise</a>.</p>
</article></main><script defer src="/assets/local-ki-fit.js"></script>'''


def emit(page,out,base):
    assets=Path(out)/'assets';assets.mkdir(exist_ok=True)
    shutil.copyfile(Path(__file__).parent/'local_fit/fit.js', assets/'local-ki-fit.js')
    (assets/'local-ki-fit.css').write_text(CSS,encoding='utf-8')
    url=page(PATH,TITLE+' | Intelligenz Welt',DESC,BODY,
        {'@context':'https://schema.org','@type':'WebApplication','name':TITLE,'url':base+PATH,'applicationCategory':'UtilitiesApplication','inLanguage':'de','description':DESC})
    f=Path(out)/PATH.strip('/')/'index.html';f.write_text(f.read_text().replace('</head>','<link rel="stylesheet" href="/assets/local-ki-fit.css"></head>',1),encoding='utf-8')
    return url
