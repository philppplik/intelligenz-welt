"""Editorial links and the reproducible local-model comparison."""
from html import escape
from pathlib import Path
from shutil import copyfile

PILLAR = '/wissen/ki-lokal/'
GUIDE = '/wissen/ki-mit-16-gb-ram/'
TITLE = 'Welche KI läuft auf 16 GB RAM?'
DESC = 'Lokale Sprachmodelle für 16 GB RAM auswählen und selbst testen: Modellgrößen, Kontext, deutsche Testprompts und ein Messblatt.'
INTRO = ('Für einen Rechner mit 16 GB RAM ist ein quantisiertes Modell mit etwa 1–4 Milliarden Parametern '
         'ein guter Einstieg. Ein 7–8B-Modell kann ebenfalls passen, wenn genug Speicher frei ist. '
         'Dateigröße, Kontext und Hardware entscheiden mit. Hier findest du Startkandidaten und ein Verfahren, um sie selbst zu vergleichen.')
ASSETS = Path(__file__).parent / 'iw_lab' / 'ram16'

# Existing editorial routes, each paired with a reader-oriented reason to follow the pillar.
READING = (
    ('/unternehmen/hugging-face/', 'Hugging Face im Porträt', 'Modelle vom Hub auf dem eigenen Rechner nutzen'),
    ('/ki-modelle/lfm2-5-1-2b-instruct/', 'Liquid AI LFM2.5 1.2B Instruct im Porträt', 'Arbeitsspeicher, GGUF und Laufzeit für lokale Modelle einordnen'),
    ('/artikel/llama-cpp-amd-benchmark-dashboard-ryzen-radeon/', 'llama.cpp auf Ryzen und Radeon', 'Lokale KI: Speicher, Laufzeit und Geräteleistung einordnen'),
    ('/artikel/llama-cpp-1-0-stabile-api-semantische-versionen/', 'Die stabile API von llama.cpp', 'Lokale Laufzeiten für den Einstieg vergleichen'),
    ('/artikel/hy-mt3-gguf-lokale-uebersetzung-llama-cpp/', 'Lokales Übersetzen mit HY-MT3', 'GGUF-Modelle lokal laden und auswählen'),
    ('/artikel/localcode-lokale-coding-agenten-mac/', 'Lokale Coding-Agenten auf dem Mac', 'Was für lokale Modelle auf dem eigenen Rechner nötig ist'),
    ('/artikel/pewdiepie-lokale-ki-kein-zehn-gpu-pflichtprogramm/', 'Lokale KI ohne GPU-Großaufbau', 'Mit einem kleineren Modell auf dem eigenen Gerät starten'),
    ('/artikel/edge0-145b-laptop-lokales-modell/', 'Edge0 und die Grenzen großer Laptopmodelle', 'Konkrete Modellgrößen für den Alltag einordnen'),
    ('/artikel/rtx-spark-notebook-lokale-ki-test/', 'Lokale KI auf einem RTX-Spark-Notebook', 'Geräte- und Modellanforderungen getrennt betrachten'),
    ('/artikel/state-of-open-source-hugging-face-herbst-2026-zahlen/', 'Open Source auf Hugging Face in Zahlen', 'Modelle, Dateiformate und Lizenzen auf dem Hub prüfen'),
)

def e(s):
    return escape(s, quote=True)

def more():
    return '<section class="iwl-more"><h2>Vertiefende Artikel und Porträts</h2><ul>' + ''.join(
        f'<li><a href="{e(url)}">{e(title)}</a></li>' for url, title, _ in READING
    ) + '</ul></section>'

def backlinks(out):
    out = Path(out)
    for path, _, label in READING:
        f = out / path.strip('/') / 'index.html'
        h = f.read_text(encoding='utf-8')
        article = path.startswith('/artikel/')
        end = '</article>' if article else '</div></main>'
        css = 'iwl-more' if article else 'p-panel'
        if h.count(end) != 1:
            raise ValueError(f'Expected exactly one editorial content boundary on {path}')
        block = (f'<aside class="{css}" aria-label="Passender Ratgeber" data-iw-pillar-link>'
                 f'<p><strong>Passender Ratgeber:</strong> <a href="{PILLAR}">{e(label)}</a></p></aside>')
        if 'data-iw-pillar-link' not in h:
            f.write_text(h.replace(end, block + end, 1), encoding='utf-8')

def build_guide(add, out, base, stamp, cards):
    dir = Path(out) / 'assets' / 'ki-16-gb'
    dir.mkdir(parents=True, exist_ok=True)
    for f in ASSETS.iterdir():
        if f.suffix in {'.csv', '.css', '.pdf', '.png', '.py', '.svg', '.txt', '.html'} and f.name != 'article.html':
            copyfile(f, dir / f.name)
    content = (ASSETS / 'article.html').read_text(encoding='utf-8')
    parts = [('/wissen/', 'KI-Wissen'), (PILLAR, 'Lokale KI')]
    crumbs = '<a href="/">Start</a>' + ''.join(f' / <a href="{u}">{e(t)}</a>' for u, t in parts)
    body = (f'<main class="w iwl iw-local"><article class="art iwl-article iw-local-article iw-ram16">'
            f'<nav class="iw-local-crumbs" aria-label="Brotkrumen">{crumbs}</nav>'
            f'<h1>{e(TITLE)}</h1><p class="iwl-answer">{e(INTRO)}</p>'
            f'<p class="iw-local-date">Stand <time datetime="{stamp}">7. Dezember 2026</time></p>'
            f'<figure class="iw16-hero"><img src="/assets/ki-16-gb/modellvergleich.svg" width="1200" height="630" alt="Vergleichsgrafik zu vier Modellpaketen; dieselben Angaben stehen in der folgenden Tabelle"><figcaption><a href="/assets/ki-16-gb/modellvergleich.svg" download>Vergleichsgrafik herunterladen</a></figcaption></figure>'
            '<nav class="iw-local-toc" aria-label="Inhaltsverzeichnis"><h2>Inhalt</h2><ol>'
            '<li><a href="#modellwahl">Modelle und Downloadgrößen</a></li><li><a href="#speicher">Wie viel Speicher wird knapp?</a></li>'
            '<li><a href="#plattform">Windows, Mac und Linux</a></li><li><a href="#externe-messungen">Externe Messung</a></li>'
            '<li><a href="#test">Drei deutsche Testaufgaben</a></li><li><a href="#downloads">Arbeitsblatt und Messskript</a></li></ol></nav>'
            f'<div class="iw-local-copy">{content}</div>'
            '<section class="iwl-more"><h2>Weiterlesen</h2>' + cards([
                (PILLAR, 'KI lokal nutzen', 'Einstieg und alle Ratgeber zur lokalen KI'),
                ('/wissen/ollama-modelle-hardware/', 'Ollama: Modelle und Hardware', 'Dateigröße, Gruppen von Modellgrößen und Speicherplanung'),
                ('/wissen/ollama-deutsch-testen/', 'Ollama auf Deutsch testen', 'Modelle anhand eigener Aufgaben prüfen'),
                ('/wissen/lm-studio/', 'LM Studio', 'Modelle grafisch herunterladen, laden und lokal ausführen'),
                ('/wissen/hugging-face-gguf/', 'GGUF auf Hugging Face', 'Modellvarianten und Quantisierung erkennen'),
                ('/unternehmen/hugging-face/#workbook', 'Hugging-Face-Workbook', 'In einer Übung Modellrechte, Zugriff und Rechenkosten prüfen. Das PDF ist über das IW-Archiv verfügbar.'),
            ]) + '</section></article></main>')
    add(GUIDE, TITLE, DESC, body, parts + [(GUIDE, TITLE)], typ='Article',
        extra={'headline': TITLE, 'datePublished': stamp, 'dateModified': stamp, 'articleSection': 'KI-Wissen',
               'mainEntityOfPage': {'@type': 'WebPage', '@id': base + GUIDE},
               'author': {'@type': 'Organization', 'name': 'Intelligenz Welt', 'url': base + '/'}})

    target = Path(out) / GUIDE.strip('/') / 'index.html'
    h = target.read_text(encoding='utf-8')
    extra_tags = (
        '<link rel="stylesheet" href="/assets/ki-16-gb/guide.css">'
        f'<meta property="og:image" content="{base}/assets/ki-16-gb/modellvergleich.png">'
        '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
        '<meta property="og:image:alt" content="Vier lokale Modellpakete für Rechner mit 16 GB RAM">'
    )
    target.write_text(h.replace('<meta property="og:type" content="website">', '<meta property="og:type" content="article">', 1).replace('</head>', extra_tags+'</head>', 1), encoding='utf-8')

def portrait_context(slug, body):
    """Answers to frequent reader questions grounded in provider and filing sources."""
    section = {
        'anthropic': '<h2>Wer steckt hinter Claude?</h2><p>Anthropic entwickelt Claude und bietet die Modelle als Anwendung und über eine API an. Der Long-Term Benefit Trust hat bestimmte Aufsichtsrechte; er ist nicht gleichbedeutend mit allen Anteilseignern.</p><p><a href="/artikel/anthropic-ipo-preisspanne-70-78-dollar/">Anthropics Börsengang und der endgültige Ausgabepreis</a></p><p><a href="/artikel/anthropic-neuronen-interpretierbarkeit-audit/">Wie Anthropic die Interpretierbarkeit von Modellen prüft</a></p>',
        'amazon': '<h2>Forschung zu offenen Gewichten</h2><p>Ergo ist ein Forschungsprojekt und kein Angebot im Nova-Katalog. <a href="/artikel/amazon-ergo-open-weights-coding-modell/">Amazon-Forschung: Ergo als Coding-Modell mit offenen Gewichten</a></p>',
        'glm-5-3': '<h2>Was kostet GLM-5.3 über die API?</h2><p>Laut <a href="https://docs.z.ai/guides/overview/pricing">Z.ai-Preisliste</a> (7. Dezember 2026) kosten je Million Tokens 1,40 US-Dollar für Eingabe, 0,26 US-Dollar für Eingaben aus dem Cache und 4,40 US-Dollar für Ausgabe. Das sind die direkten API-Tarife, nicht die Preise des Coding-Plans oder von GLM-5.3-Flash.</p>',
        'mistral-ocr-4-1': '<h2>Wie liest OCR 4.1 ein PDF aus?</h2><p>Der <a href="https://docs.mistral.ai/api/endpoint/ocr">OCR-Endpunkt</a> verarbeitet PDF- oder Bildeingaben und kann Texte seitenweise als Markdown zurückgeben. Positionsangaben und Konfidenzwerte helfen bei der Prüfung. Kontrolliere Zahlen, Tabellen und Spalten am Original, besonders bei schiefen oder schlecht lesbaren Scans.</p>',
    }.get(slug)
    if not section:
        return body
    marker = '</p><p class="p-stand">'
    if marker not in body:
        raise ValueError(f'Portrait lead missing: {slug}')
    # Keep the original editorial structure; put the answer just after the source date.
    before, lead = body.split(marker, 1)
    date, rest = lead.split('</p>', 1)
    return before + marker + date + '</p><section class="p-panel">' + section + '</section>' + rest
