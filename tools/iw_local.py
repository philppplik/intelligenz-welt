"""Static, source-led guides to running and evaluating local AI."""
import html
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'iw_lab'
CHECKED = '2026-12-07'
CLUSTERS = {
    'ollama': ('Ollama', 'Modelle im Terminal starten, per API einbinden und Fehler systematisch eingrenzen'),
    'lm-studio': ('LM Studio', 'Modelle auf dem Desktop laden, Dokumente offline auswerten und lokale Clients anschließen'),
    'hugging-face': ('Hugging Face', 'Modelle, Datensätze, Demos und Lizenzen einordnen, bevor du etwas herunterlädst'),
    'llama-cpp': ('llama.cpp', 'GGUF-Modelle mit einer schlanken Kommandozeilen-Laufzeit testen'),
    'jan': ('Jan', 'Eine Desktop-Oberfläche für lokale KI ausprobieren'),
    'gpt4all': ('GPT4All', 'Lokale Modelle und Dokumente in einer Desktop-App nutzen'),
    'mlx': ('MLX', 'Lokale Modelle und Quantisierung auf Apple Silicon einordnen'),
}
BASE_GUIDE = ('/wissen/ki-lokal/', 'Lokale KI: Der Einstieg', 'Wann lokale Modelle sinnvoll sind und worauf es bei Speicher, Laufzeit und Datenschutz ankommt')


def esc(s):
    return html.escape(str(s), quote=True)


def link(slug):
    return '/wissen/' + slug + '/'


def load_guides():
    result = {}
    seen = {'ki-lokal'}
    for key in CLUSTERS:
        file = DATA / ('local-' + key + '.json')
        if not file.exists():
            continue
        rows = json.loads(file.read_text(encoding='utf-8'))
        extra = DATA / ('local-round2-' + key + '.json')
        if extra.exists():
            rows += json.loads(extra.read_text(encoding='utf-8'))
        assert rows and rows[0]['slug'] == key, key
        for row in rows:
            slug = row['slug']
            assert re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug), slug
            assert slug not in seen and (slug == key or slug.startswith(key + '-')), slug
            seen.add(slug)
            assert row['title'].strip() and row['description'].strip(), slug
            assert len(row['sections']) >= 4 and len(row['sources']) >= 2, slug
            for heading, paragraphs in row['sections']:
                assert isinstance(heading, str) and heading.strip(), slug
                assert isinstance(paragraphs, list) and all(isinstance(p, str) and p.strip() for p in paragraphs), slug
            for label, url in row['sources']:
                u = urlsplit(url)
                assert label and u.scheme == 'https' and u.hostname and not u.username and not u.password, slug
        result[key] = rows
    return result


def display(s):
    return str(s).strip().rstrip('.').rstrip()


VISUALS = {
    'ollama': ('Ein lokaler Modellaufruf', ('Terminal oder App', 'Lokale Laufzeit', 'Geladenes Modell'), 'Im lokalen Setup bleiben Anfrage und Antwort auf dem Rechner. Downloads und Cloud-Modelle sind getrennte Fälle.'),
    'lm-studio': ('Von der Modelldatei zur Antwort', ('Modelldatei', 'LM Studio', 'Chat oder lokale API'), 'Die Modelldatei muss heruntergeladen und geladen sein, bevor der Chat offline laufen kann.'),
    'hugging-face': ('Den Hub richtig lesen', ('Repository wählen', 'Karte und Lizenz prüfen', 'Passendes Artefakt laden'), 'Der Hub ist die Quelle. Die Modellrechnung kann auf dem eigenen Gerät oder über einen externen Dienst laufen.'),
}


def process_diagram(key):
    title, steps, caption = VISUALS[key]
    items = ''.join(f'<li><span aria-hidden="true">{i:02}</span><strong>{esc(step)}</strong></li>' for i,step in enumerate(steps,1))
    return (f'<figure class="iw-local-diagram" aria-label="{esc(title)}"><ol>{items}</ol>'
            f'<figcaption>{esc(caption)}</figcaption></figure>')


SYNTHETIC_PROMPT = ('Fasse dieses fiktive Briefing in drei Stichpunkten zusammen. Übernimm Datum und Namen unverändert. '
    'Fehlende Angaben bitte als nicht genannt markieren. Briefing: Mira erstellt bis zum 18. März zwei Entwürfe. '
    'Jonas prüft beide am 19. März. Die Freigabe ist noch offen.')


def shared_example(key):
    if key == 'hugging-face':
        instructions = ('Öffne die Dateien und wähle den einzelnen Q8_0-Checkpoint aus dem Repository des Modellteams. '
                        'Notiere die Revision, bevor du herunterlädst. Importiere genau diese Datei anschließend in eine lokale Laufzeit.')
    elif key == 'ollama':
        instructions = ('Lege ein Modelfile an. Die Zeile <code>FROM ./Qwen3-1.7B-Q8_0.gguf</code> '
                        'verweist auf die im gleichen Ordner gespeicherte Datei. Lege das lokale Modell mit '
                        '<code>ollama create qwen-vergleich -f Modelfile</code> an und starte es mit '
                        '<code>ollama run qwen-vergleich</code>. Siehe <a href="https://docs.ollama.com/import">Import-Anleitung</a>.')
    else:
        instructions = ('Importiere dieselbe GGUF-Datei über den '
                        '<a href="https://lmstudio.ai/docs/app/advanced/import-model">dokumentierten lokalen Modellimport</a>. '
                        'Wähle sie im Chat aus, statt eine ähnlich benannte Variante erneut herunterzuladen.')
    return ('<section class="iw-local-case"><h2>Ein Modell für drei Workflows</h2>'
            '<p>Gemeinsames Beispiel: <a href="https://huggingface.co/Qwen/Qwen3-1.7B-GGUF/tree/main">Qwen3-1.7B-GGUF vom Modellteam</a>, '
            'Variante Q8_0 (rund 1,83 GB auf dem Laufwerk; der Arbeitsspeicherbedarf ist höher). '+instructions+'</p>'
            '<h3>Testprompt</h3><blockquote>'+esc(SYNTHETIC_PROMPT)+'</blockquote>'
            '<p>Vergleiche, ob beide Laufzeiten Datum, Zuständigkeiten und die offene Freigabe korrekt übernehmen. '
            'Notiere Revision, Kontext, Laufzeitversion und Einstellungen. Das ist eine Übung, keine Leistungsmessung der Redaktion.</p></section>')


def lookup(rows):
    return [(link(row['slug']), display(row['title']), row['description']) for row in rows]


def render_para(text):
    fence = re.fullmatch(r'```(?:[a-zA-Z0-9_+-]+)?\n(.+?)\n```', text.strip(), flags=re.S)
    if fence:
        return '<pre tabindex="0"><code>' + esc(fence[1]) + '</code></pre>'
    spans = re.split(r'(`[^`\n]+`)', text)
    return '<p>' + ''.join('<code>'+esc(x[1:-1])+'</code>' if i % 2 else esc(x) for i,x in enumerate(spans)) + '</p>'


def overview(groups, cards):
    if not groups:
        return ''
    links = [(link(key), CLUSTERS[key][0], CLUSTERS[key][1]) for key in groups]
    return ('<section class="iwl-more iw-local-entry" id="lokale-ki"><h2>KI lokal nutzen</h2>'
            '<p>Such dir den passenden Einstieg: Modelle im Terminal starten, am Desktop ausprobieren oder auf dem Hub prüfen und herunterladen.</p>'
            + cards(links) + '</section>')


def add_guides(add, groups, cards, base):
    for key, rows in groups.items():
        name = CLUSTERS[key][0]
        for row in rows:
            slug, title, desc = row['slug'], display(row['title']), row['description']
            main = slug == key
            section_ids = [(f'abschnitt-{i}', display(h), paras) for i,(h,paras) in enumerate(row['sections'],1)]
            toc = ''.join(f'<li><a href="#{sid}">{esc(h)}</a></li>' for sid,h,_ in section_ids)
            body = ''.join(f'<section id="{sid}"><h2>{esc(h)}</h2>'+''.join(map(render_para,paras))+'</section>' for sid,h,paras in section_ids)
            sources = ''.join(f'<li><a href="{esc(url)}">{esc(label)}</a></li>' for label,url in row['sources'])
            recs = [x for x in lookup(rows) if x[0] != link(slug)]
            if not main:
                recs = recs[:4]
            else:
                recs += [(link(other),CLUSTERS[other][0],CLUSTERS[other][1]) for other in groups if other != key]
            if key == 'hugging-face' and main:
                recs.append(('/unternehmen/hugging-face/', 'Hugging Face im Porträt', 'Unternehmen und Plattform redaktionell eingeordnet'))
            if (main and key in ('ollama','lm-studio','hugging-face') or
                    slug in ('ollama-modelle-hardware','ollama-deutsch-testen','lm-studio-kontextfenster','hugging-face-gguf')):
                from iw_reach import GUIDE, TITLE, DESC
                recs.insert(0, (GUIDE, TITLE, DESC))
            recs.append(BASE_GUIDE)
            crumbs = [('/wissen/','KI-Wissen'),('/wissen/ki-lokal/','Lokale KI')]
            if not main:
                crumbs.append((link(key), name))
            nav = '<a href="/">Start</a>' + ''.join(f' <span aria-hidden="true">/</span> <a href="{esc(url)}">{esc(label)}</a>' for url,label in crumbs)
            article = (f'<main class="w iwl iw-local"><article class="art iwl-article iw-local-article"><nav class="iw-local-crumbs" aria-label="Brotkrumen">{nav}</nav>'
                       f'<h1>{esc(title)}</h1><p class="iw-local-deck">{esc(desc)}</p><p class="iw-local-date">Stand <time datetime="{CHECKED}">7. Dezember 2026</time></p>'
                       + (process_diagram(key) if main and key in VISUALS else "") +
                       f'<nav class="iw-local-toc" aria-label="Inhaltsverzeichnis"><h2>Inhalt</h2><ol>{toc}</ol></nav>'
                       f'<div class="iw-local-copy">{body}'+(shared_example(key) if main and key in VISUALS else "")+'</div>'
                       f'<section class="iw-local-sources"><h2>Quellen</h2><ul>{sources}</ul></section>' 
                       f'<section class="iwl-more iw-local-more"><h2>Weiterlesen</h2>{cards(recs)}</section></article></main>')
            add(link(slug),title,desc,article,crumbs+[(link(slug),title)],typ='Article',
                extra={'headline':title,'datePublished':CHECKED,'dateModified':CHECKED,
                       'mainEntityOfPage':{'@type':'WebPage','@id':base+link(slug)},
                       'author':{'@type':'Organization','name':'Intelligenz Welt','url':base+'/'},
                       'isPartOf':{'@type':'CollectionPage','@id':base+'/wissen/#page','name':'KI-Wissen'},
                       'citation':[url for _,url in row['sources']]})
