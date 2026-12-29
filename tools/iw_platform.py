"""Static German editorial entry points. The demo never sends inputs or calls a model."""
import hashlib
import html
import json
import os
import re
import shutil
from pathlib import Path
from urllib.parse import urlsplit
from articles import load, card
from iw_local import load_guides, overview, add_guides
from iw_reach import PILLAR, GUIDE, TITLE as RAM_TITLE, DESC as RAM_DESC, build_guide, more as reach_more
from zoneinfo import ZoneInfo
from datetime import datetime

ROOT = Path(__file__).resolve().parent
LAB = ROOT / 'iw_lab'
STAMP = '2026-12-07'
LAB_DESC = 'KI auf Deutsch ausprobieren: Drei kostenlose Aufgaben mit festen Beispielen. Texte zusammenfassen, Begriffe erklären und Entwürfe schreiben.'
TOPICS = [
    ('modelle-tools', 'Modelle & Tools', 'Neue Modelle, Assistenten und die Werkzeuge, die daraus entstehen.', {'modelle','tools'}, '', (('/thema/modelle/', 'Modelle'),('/thema/tools/', 'Tools'))),
    ('unternehmen', 'Unternehmen & Startups', 'Wer KI baut, finanziert und in Produkte bringt.', set(), r'\b(startup|finanzierung|übernahme|big tech|investoren|bewertung|börsengang)\w*', (('/unternehmen/', 'Unternehmens-Portraits'),)),
    ('forschung', 'Forschung', 'Studien und technische Ergebnisse, mit Fragen zur Aussagekraft.', set(), r'\b(forschung|studie|benchmark|evals?|paper|labor|universität|datensatz)\w*', (('/modelle/', 'Modell-Radar'),)),
    ('praxis', 'Praxis & Kreativ', 'Anleitungen und Beispiele für Arbeit, Medien und Gestaltung.', {'praxis'}, r'\b(fotografie|bildgenerator|design|kreativ|workflow|videoschnitt)\w*', (('/thema/praxis/', 'Alle Praxisartikel'),(PILLAR, 'KI lokal nutzen'),(GUIDE, RAM_TITLE))),
    ('politik', 'Politik & Recht', 'Regulierung, Datenschutz und die Frage, wer wofür verantwortlich ist.', set(), r'\b(regulierung|gesetz|ai act|behörde|datenschutz|urheberrecht|verordnung)\w*', (('/wissen/ki-api/', 'Datenwege bei KI-APIs'),)),
]

def e(s): return html.escape(str(s), quote=True)

def json_script(obj): return json.dumps(obj, ensure_ascii=False).replace('<', '\\u003c')

def breadcrumb(base, parts):
    entries = [('/', 'Intelligenz Welt')] + parts
    return {'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[
        {'@type':'ListItem','position':i,'name':label,'item':base+path} for i,(path,label) in enumerate(entries,1)]}

DAYS = ['Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag', 'Sonntag']
MONTHS_DE = ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember']


def dateline_label():
    import datetime
    try:
        from zoneinfo import ZoneInfo
        now = datetime.datetime.now(ZoneInfo('Europe/Berlin'))
    except Exception:
        now = datetime.datetime.now()
    return '%s, %d. %s %d' % (DAYS[now.weekday()], now.day, MONTHS_DE[now.month - 1], now.year), now.date().isoformat()


def topic_bar():
    label, iso = dateline_label()
    return ('<div class="iwd-line"><nav class="iwl-topics" aria-label="Rubriken"><strong>Im Fokus</strong>' + ''.join(
        f'<a href="/rubriken/#{slug}">{e(label_)}</a>' for slug, label_, *_ in TOPICS)
        + f'</nav><time datetime="{iso}">{e(label)}</time></div>')

def cards(links):
    return '<div class="iwl-cards">' + ''.join(
        f'<a href="{e(url)}"><strong>{e(title)}</strong><span>{e(desc)}</span></a>' for url,title,desc in links) + '</div>'

def patch_homepage_sections(h):
    marker='<section class="hp-feature" aria-label="Aufmacher und aktuelle Meldungen">'
    if marker not in h: raise RuntimeError('IW homepage editorial anchor missing')
    h=h.replace(marker,topic_bar()+marker,1)
    labCard=cards([(PILLAR,'KI lokal nutzen','Ollama, LM Studio und Hugging Face: Modelle auf dem eigenen Rechner starten.'),(GUIDE,RAM_TITLE,'Modellgrößen einschätzen und mit deutschen Prompts selbst vergleichen.'),('/wissen/','KI-Wissen','Weitere Ratgeber mit Beispielen und Primärquellen.'),('/rubriken/','Nach Themen lesen','Modelle, Forschung, Praxis und mehr.')])
    grid_marker='<section id="archiv" aria-labelledby="neueste-artikel">'
    if grid_marker not in h: raise RuntimeError('IW homepage archive anchor missing')
    return h.replace(grid_marker,'<section class="iwl-more" aria-labelledby="iwl-home"><div class="iw-rail-left"><div class="iw-rail-panel"><h2 id="iwl-home">KI selbst ausprobieren</h2>'+labCard+'</div></div></section>'+grid_marker,1)


def classify(article, topic):
    _,_,_,sections,pattern,_ = topic
    if article.get('sponsored') or article['section'] == 'ueberblick': return False
    if article['section'] in sections: return True
    key = ' '.join((article['title'],article['dek'],*article.get('tags',[]))).lower()
    return bool(pattern and re.search(pattern,key))

def preview():
    configured=json.loads((LAB/'preview.json').read_text(encoding='utf-8'))['origin']
    origin=(os.environ.get('IW_FREE_AI_DEV_ORIGIN') or configured).strip()
    if not origin: return ''
    u=urlsplit(origin)
    dev = bool(os.environ.get('IW_FREE_AI_DEV_ORIGIN'))
    # Only a deployed IW preview host can become a public data destination in a build.
    cloud = u.scheme=='https' and re.fullmatch(r'iw-ki-[a-z0-9-]+[.]wasmer[.]app', u.hostname or '') and u.port is None
    local = dev and u.scheme=='http' and u.hostname in ('localhost','127.0.0.1') and u.port is not None
    if u.username or u.password or u.path or u.query or u.fragment or not (cloud or local): raise ValueError('Invalid IW preview origin')
    return f'''<section class="iwl-box iwl-preview" id="iwl-preview" data-origin="{e(origin)}" aria-labelledby="iwl-preview-heading">
    <h2 id="iwl-preview-heading">Live-Vorschau mit Zugangscode</h2>
    <p>Bei „Antwort erzeugen“ wird der eingegebene Text zur Verarbeitung an den Modellanbieter übermittelt. Verwende nur Beispieldaten oder nicht vertrauliche Texte ohne persönliche Angaben. <a href="/datenschutz/#ki-labor">Informationen zur Verarbeitung</a></p>
    <form id="iwl-preview-form" autocomplete="off"><fieldset>
      <label for="iwl-preview-code">Zugangscode</label><input id="iwl-preview-code" type="password" maxlength="160" required autocomplete="off" spellcheck="false">
      <label for="iwl-preview-task">Aufgabe</label><select id="iwl-preview-task"><option value="zusammenfassen">Text zusammenfassen</option><option value="erklaeren">Einfach erklären</option><option value="entwurf">Entwurf schreiben</option></select>
      <label for="iwl-preview-prompt">Beispieltext</label><textarea id="iwl-preview-prompt" rows="5" maxlength="7000" required aria-describedby="iwl-preview-status"></textarea>
      <label class="iwl-check"><input id="iwl-preview-ack" type="checkbox" required> Ich sende keinen vertraulichen Text und keine personenbezogenen Daten.</label>
      <button id="iwl-preview-submit" type="submit" disabled>Antwort erzeugen</button>
    </fieldset></form>
    <p role="status" id="iwl-preview-status">Verfügbarkeit wird geprüft …</p><div class="iwl-out" id="iwl-preview-result" aria-live="polite"></div></section>
    <script src="/assets/iw-lab/preview.js" defer></script>'''

def build_platform(page, out, base):
    out = Path(out)
    dst = out / 'assets' / 'iw-lab'
    dst.mkdir(parents=True, exist_ok=True)
    for name in ('lab.css','lab.js','preview.js','lab.svg'): shutil.copyfile(LAB / name, dst / name)
    style_version = hashlib.sha256((LAB/'lab.css').read_bytes()).hexdigest()[:12]
    style = f'<link rel="stylesheet" href="/assets/iw-lab/lab.css?v={style_version}">'
    paths = []
    def add(path, title, desc, body, crumbs, typ='WebPage', extra=None):
        target = out / path.strip('/') / 'index.html'
        if target.exists(): raise ValueError(f'Platform output would replace existing page: {path}')
        primary = {'@context':'https://schema.org','@type':typ,'@id':base+path+'#page','url':base+path,
                   'name':title,'description':desc,'inLanguage':'de-DE','publisher':{'@type':'Organization','name':'Intelligenz Welt','url':base}}
        if extra: primary.update(extra)
        page(path,title+' | Intelligenz Welt',desc,body,[primary,breadcrumb(base,crumbs)])
        text = target.read_text(encoding='utf-8')
        search_link = '<a class="l" href="/suche/">'
        text = text.replace(search_link, '<a class="l" href="/artikel/">Artikel</a>' + search_link, 1)
        target.write_text(text.replace('</head>',style+'</head>',1),encoding='utf-8')
        paths.append(path)
    pillars = json.loads((LAB / 'pillars.json').read_text(encoding='utf-8'))
    assert len(pillars)==10 and len({p['slug'] for p in pillars})==10
    local_groups = load_guides()
    local_overview = overview(local_groups, cards)
    p_links = [('/wissen/'+p['slug']+'/',p['label'],p['description']) for p in pillars]
    launch_links=[x for x in p_links if x[0] in ('/wissen/kostenlose-ki-tools/','/wissen/ki-prompts/','/wissen/ki-lokal/')]
    preview_html=preview()
    landings=json.loads((LAB/'landing.json').read_text(encoding='utf-8'))
    lab_landings=[('/werkzeuge/'+x['slug']+'/',x['title'],x['description']) for x in landings]
    examples = json.loads((LAB/'examples.json').read_text(encoding='utf-8'))
    opts = ''.join(f'<option value="{i}">{e(x["label"])}</option>' for i,x in enumerate(examples))
    lab = f'''<main class="w iwl"><section class="iwl-hero">
      <img src="/assets/iw-lab/lab.svg" width="600" height="420" alt="" aria-hidden="true">
      <h1>KI ausprobieren</h1><p>Was kommt heraus, wenn du denselben Text zusammenfassen, erklären oder neu formulieren lässt? Probier es an drei Beispielen aus.</p>
      <a class="iwl-cta" href="#beispiele">Beispiel ausprobieren ↓</a></section>
      <div class="iwl-controls" id="beispiele">
      <section class="iwl-box" aria-labelledby="iwl-in-h"><h2 id="iwl-in-h">Was soll die KI tun?</h2>
      <p class="iwl-help">Diese Demo zeigt vorbereitete Antworten. Es wird kein KI-Modell aufgerufen.</p>
      <label for="iwl-task">Aufgabe</label><select id="iwl-task"><option value="zusammenfassen">Text zusammenfassen</option><option value="erklaeren">Einfach erklären</option><option value="entwurf">Entwurf schreiben</option></select>
      <label for="iwl-sample">Beispieltext</label><select id="iwl-sample">{opts}</select>
      <div class="iwl-sample" id="iwl-text">{e(examples[0]['text'])}</div>
      <button id="iwl-run" type="button" disabled>Beispiel anzeigen</button>
      </section>
      <section class="iwl-box" aria-labelledby="iwl-out-h"><h2 id="iwl-out-h">So könnte die Antwort aussehen</h2>
      <p class="iwl-help">Achte darauf, welche Details die Antwort übernimmt und welche sie weglässt.</p>
      <div class="iwl-out" id="iwl-result" aria-live="polite">Wähle eine Aufgabe und starte das Beispiel.</div>
      <button id="iwl-copy" class="iwl-copy" type="button" disabled>Antwort kopieren</button><p class="iwl-help" id="iwl-status" role="status"></p>
      <noscript><p>Beispiel: Dienstag Entwürfe ansehen, bis Mittwoch Rückmeldung geben, Donnerstag entscheiden.</p></noscript>
      </section></div>
      <p class="iwl-disclaimer">Die Demo braucht kein Konto und nimmt keinen Freitext an. Sie sendet keine Beispieltexte an einen KI-Anbieter. Mehr zum <a href="/datenschutz/">Datenschutz</a>.</p>
      {preview_html}
      <section class="iwl-more"><h2>Derselbe Text, drei verschiedene Ziele</h2>
      <p>Eine Zusammenfassung spart Details. Eine Erklärung macht aus Fachbegriffen verständliche Bilder. Ein Entwurf nimmt dir den ersten Satz ab. Prüfe bei allen drei, ob Namen, Fristen und Aussagen zur Vorlage passen.</p>
      <p>Ein Prompt zum Mitnehmen: „Fasse den Text in drei Stichpunkten zusammen. Übernimm Zahlen und Termine exakt. Kennzeichne fehlende Informationen statt sie zu ergänzen.“</p></section>
      <section class="iwl-more"><h2>Vorlagen für deine Aufgabe</h2>{cards(lab_landings)}</section>
      <section class="iwl-more"><h2>Finde einen passenden Einstieg</h2>{cards(launch_links)}</section></main>
      <script id="iwl-examples" type="application/json">{json_script(examples)}</script><script src="/assets/iw-lab/lab.js" defer></script>'''
    add('/ki-chat/','KI-Chat ausprobieren: kostenlose Beispieldemo auf Deutsch',LAB_DESC,lab,[('/ki-chat/','KI-Labor')])
    arts = load(datetime.now(ZoneInfo('Europe/Berlin')), set())
    t_html = []
    seen = set()
    for topic in TOPICS:
        slug, label, intro, _, _, links = topic
        # Avoid letting articles that mention the same term fill every row.
        selected = [a for a in arts if a['slug'] not in seen and classify(a,topic)][:4]
        seen.update(a['slug'] for a in selected)
        legacy = ''.join(f'<a href="{e(path)}">{e(name)} →</a>' for path,name in links)
        t_html.append(f'<section class="iwl-more" id="{slug}"><h2>{e(label)}</h2><p>{e(intro)}</p>'
                      + ('<div class="cards">'+''.join(card(a) for a in selected)+'</div>' if selected else '')
                      + '<div class="iwl-topics">'+legacy+'</div></section>')
    add('/rubriken/','KI-Rubriken: Modelle, Forschung, Praxis und Regulierung',
        'Finde KI-Artikel nach Thema: Modelle und Tools, Unternehmen und Startups, Forschung, kreative Praxis sowie Politik und Recht.',
        '<main class="w iwl"><div class="hero"><h1>Rubriken</h1><p>Von der Modellankündigung bis zum Einsatz im Alltag. Fünf Themen, um die richtigen Beiträge schneller zu finden.</p></div>'
        + topic_bar()+''.join(t_html)+'</main>',[('/rubriken/','Rubriken')],typ='CollectionPage')
    add('/wissen/','KI-Wissen: praktische Ratgeber für Alltag, Arbeit und Technik',
        'KI-Ratgeber mit Praxisbeispielen und Primärquellen: kostenlose Tools, Prompts, Recherche, lokale KI und API-Kosten.',
        '<main class="w iwl"><div class="hero"><h1>KI-Wissen</h1><p>Erst verstehen, dann ausprobieren. Die Ratgeber helfen dir, das richtige Werkzeug zu wählen und Kosten und Datenwege zu prüfen.</p></div>'
        + ''.join('<section class="iwl-more"><h2>'+e(group)+'</h2>'+cards([x for x in p_links if x[0].strip('/').split('/')[-1] in slugs])+'</section>' for group,slugs in (
            ('Anfangen', {'kostenlose-ki-tools','chatgpt-alternativen','ki-prompts'}),
            ('Im Alltag anwenden', {'ki-bildgeneratoren','ki-recherche','ki-im-buero','ki-agenten'}),
            ('Technik und Kosten verstehen', {'ki-lokal','ki-api','ki-api-kosten'})))
        +local_overview+'</main>',[('/wissen/','KI-Wissen')],typ='CollectionPage')
    for p in pillars:
        path='/wissen/'+p['slug']+'/'
        sections=''.join(f'<section id="abschnitt-{i}"><h2>{e(h)}</h2><p>{e(t)}</p></section>' for i,(h,t) in enumerate(p['sections'],1))
        sources=''.join(f'<li><a href="{e(url)}">{e(label)}</a></li>' for label,url in p['sources'] if url.startswith(('https://','/')))
        group={'kostenlose-ki-tools':('chatgpt-alternativen','ki-prompts'),'ki-api':('ki-api-kosten','ki-lokal'),
               'ki-lokal':('ki-api','kostenlose-ki-tools'),'chatgpt-alternativen':('kostenlose-ki-tools','ki-prompts'),
               'ki-prompts':('ki-im-buero','ki-recherche'),'ki-bildgeneratoren':('ki-prompts','kostenlose-ki-tools'),
               'ki-agenten':('ki-api','ki-im-buero'),'ki-recherche':('ki-prompts','ki-im-buero'),
               'ki-api-kosten':('ki-api','ki-lokal'),'ki-im-buero':('ki-prompts','ki-agenten')}
        related=[x for x in p_links if x[0].strip('/').split('/')[-1] in group[p['slug']]]+[('/ki-chat/','Zum KI-Labor','Vergleiche drei Antworten an einem Beispiel.')]
        if p['slug'] == 'ki-agenten':
            related += [
                ('/artikel/agentic-eval-aufbau-pflege-leitfaden/', 'Agenten-Evals aufbauen und pflegen', ''),
                ('/artikel/agenten-schwaerme-tempo-statt-qualitaet/', 'Wann Agenten-Schwärme schneller sind, aber nicht besser', ''),
            ]
        reading=''.join(f'<li><a href="{e(u)}">{e(t)}</a></li>' for u,t,_ in related)
        body=(f'<main class="w iwl"><article class="art iwl-article"><nav aria-label="Brotkrumen"><a href="/">Start</a> / <a href="/wissen/">KI-Wissen</a></nav>'
              f'<h1>{e(p["title"])}</h1><p class="meta">Stand: <time datetime="{STAMP}">7. Dezember 2026</time></p>'
              f'<p class="iwl-answer">{e(p["intro"])}</p>'
              + (cards([(GUIDE, RAM_TITLE, RAM_DESC)]) if path == PILLAR else '')
              + f'{sections}<section><h2>Quellen</h2><ul>{sources}</ul></section>'
              + (local_overview + reach_more() if path == PILLAR else '')
              + f'<nav class="iwl-more" aria-label="Weiterlesen"><h2>Weiterlesen</h2><ul>{reading}</ul></nav></article></main>')
        add(path,p['title'],p['description'],body,[('/wissen/','KI-Wissen'),(path,p['label'])],typ='Article',
            extra={'headline':p['title'],'dateModified':STAMP,'datePublished':STAMP,'mainEntityOfPage':base+path})
    add_guides(add, local_groups, cards, base)
    build_guide(add, out, base, STAMP, cards)
    for entry in landings:
        path='/werkzeuge/'+entry['slug']+'/'
        heading=entry['title']
        task='/ki-chat/?aufgabe='+entry['task']+'#beispiele'
        details=''.join(f'<section><h2>{e(h)}</h2><p>{e(t)}</p></section>' for h,t in entry['checks'])
        body=(f'<main class="w iwl"><article class="art iwl-article"><nav aria-label="Brotkrumen"><a href="/">Start</a> / <a href="/ki-chat/">KI-Labor</a></nav>'
              f'<h1>{e(heading)}</h1><p class="iwl-answer">{e(entry["intro"])}</p>'
              f'<p><a class="btn" href="{e(task)}">Beispieldemo ausprobieren</a></p>'
              f'<section><h2>Prompt zum Kopieren</h2><blockquote>{e(entry["prompt"])}</blockquote></section>'
              f'<section><h2>Vorher und nachher</h2><h3>Ausgangstext</h3><div class="iwl-sample">{e(entry["source"])}</div>'
              f'<h3>Eine mögliche Antwort</h3><div class="iwl-out">{e(entry["example"])}</div><p>Vorbereitetes Beispiel, keine Live-Modellausgabe.</p></section>{details}'
              f'<p><a href="/wissen/{e(entry["pillar"])}/">Im passenden KI-Ratgeber weiterlesen</a>.</p></article></main>')
        add(path,heading,entry['description'],body,[('/ki-chat/','KI-Labor'),(path,heading)])
    old=out/'wissen'/'openrouter'/'index.html'
    old.parent.mkdir(parents=True,exist_ok=True)
    old.write_text('<!doctype html><html lang="de"><head><meta charset="utf-8"><title>KI-API-Ratgeber verschoben</title>'
                   '<link rel="canonical" href="'+base+'/wissen/ki-api/"><meta name="robots" content="noindex,follow">'
                   '<meta http-equiv="refresh" content="0;url=/wissen/ki-api/"></head>'
                   '<body><p>Weiter zum <a href="/wissen/ki-api/">KI-API-Ratgeber</a>.</p></body></html>',encoding='utf-8')
    hp = out / 'index.html'
    hp.write_text(patch_homepage_sections(hp.read_text(encoding='utf-8')), encoding='utf-8')
    # Existing article URLs, the article sitemap and the newsroom feeds stay untouched.
    nav_rx = re.compile(r'(<nav class="menu" id="menu" aria-label="Hauptnavigation">)(.*?)(</nav>)',re.S)
    for f in out.rglob('*.html'):
        h=f.read_text(encoding='utf-8')
        if not nav_rx.search(h): continue
        def links(m):
            rub = '<a class="l" href="/rubriken/"'+(' aria-current="page"' if f.parent.name=='rubriken' else '')+'>Rubriken</a>'
            # Keep the static demo and editorial links, but do not promote the unavailable backend in the shared menu.
            return m[1]+m[2]+rub+m[3]
        h=nav_rx.sub(links,h,count=1)
        if style not in h: h=h.replace('</head>',style+'</head>',1)
        f.write_text(h,encoding='utf-8')
    sitemap=out/'sitemap.xml'; xml=sitemap.read_text(encoding='utf-8')
    additions=''.join(f'<url><loc>{base}{path}</loc><lastmod>{STAMP}</lastmod></url>' for path in paths)
    sitemap.write_text(xml.replace('</urlset>',additions+'</urlset>',1),encoding='utf-8')
    inventory = out/'llms.txt'
    if inventory.exists() and local_groups:
        from iw_local import CLUSTERS
        link_lines = [
            '- [Lokale KI]('+base+'/wissen/ki-lokal/): Grundlagen und Übersicht aller Reihen.'
        ] + [
            '- ['+CLUSTERS[key][0]+']('+base+'/wissen/'+key+'/): '+description
            for key,(_,description) in CLUSTERS.items() if key in local_groups
        ]
        previous = inventory.read_text(encoding='utf-8')
        marker = '\n## Lokale KI und Praxisratgeber\n'
        if marker not in previous:
            inventory.write_text(previous.rstrip()+'\n'+marker+'\n'+'\n'.join(link_lines)+'\n',encoding='utf-8')
    print(f'IW platform: {len(paths)} pages')
