"""Static German editorial entry points. The demo never sends inputs or calls a model."""
import html
import json
import re
import shutil
from pathlib import Path
from articles import load, card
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
    ('praxis', 'Praxis & Kreativ', 'Anleitungen und Beispiele für Arbeit, Medien und Gestaltung.', {'praxis'}, r'\b(fotografie|bildgenerator|design|kreativ|workflow|videoschnitt)\w*', (('/thema/praxis/', 'Alle Praxisartikel'),('/ki-chat/', 'KI-Labor'))),
    ('politik', 'Politik & Recht', 'Regulierung, Datenschutz und die Frage, wer wofür verantwortlich ist.', set(), r'\b(regulierung|gesetz|ai act|behörde|datenschutz|urheberrecht|verordnung)\w*', (('/wissen/openrouter/', 'Datenwege bei OpenRouter'),)),
]

def e(s): return html.escape(str(s), quote=True)

def json_script(obj): return json.dumps(obj, ensure_ascii=False).replace('<', '\\u003c')

def breadcrumb(base, parts):
    entries = [('/', 'Intelligenz Welt')] + parts
    return {'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[
        {'@type':'ListItem','position':i,'name':label,'item':base+path} for i,(path,label) in enumerate(entries,1)]}

def topic_bar():
    return '<nav class="iwl-topics" aria-label="Rubriken">' + ''.join(
        f'<a href="/rubriken/#{slug}">{e(label)}</a>' for slug,label,*_ in TOPICS) + '</nav>'

def cards(links):
    return '<div class="iwl-cards">' + ''.join(
        f'<a href="{e(url)}"><strong>{e(title)}</strong><span>{e(desc)}</span></a>' for url,title,desc in links) + '</div>'

def classify(article, topic):
    _,_,_,sections,pattern,_ = topic
    if article.get('sponsored') or article['section'] == 'ueberblick': return False
    if article['section'] in sections: return True
    key = ' '.join((article['title'],article['dek'],*article.get('tags',[]))).lower()
    return bool(pattern and re.search(pattern,key))

def build_platform(page, out, base):
    out = Path(out)
    dst = out / 'assets' / 'iw-lab'
    dst.mkdir(parents=True, exist_ok=True)
    for name in ('lab.css','lab.js','lab.svg'): shutil.copyfile(LAB / name, dst / name)
    style = '<link rel="stylesheet" href="/assets/iw-lab/lab.css">'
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
    assert {p['slug'] for p in pillars} == {'kostenlose-ki-tools','openrouter','ki-lokal'}
    p_links = [('/wissen/'+p['slug']+'/',p['label'],p['description']) for p in pillars]
    examples = json.loads((LAB/'examples.json').read_text(encoding='utf-8'))
    opts = ''.join(f'<option value="{i}">{e(x["label"])}</option>' for i,x in enumerate(examples))
    lab = f'''<main class="w iwl"><section class="iwl-hero">
      <img src="/assets/iw-lab/lab.svg" width="600" height="420" alt="" aria-hidden="true">
      <h1>KI ausprobieren.</h1><p>Was kommt heraus, wenn du denselben Text zusammenfassen, erklären oder neu formulieren lässt? Probier es an drei Beispielen aus.</p>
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
      <section class="iwl-more"><h2>Derselbe Text, drei verschiedene Ziele.</h2>
      <p>Eine Zusammenfassung spart Details. Eine Erklärung macht aus Fachbegriffen verständliche Bilder. Ein Entwurf nimmt dir den ersten Satz ab. Prüfe bei allen drei, ob Namen, Fristen und Aussagen zur Vorlage passen.</p>
      <p>Ein Prompt zum Mitnehmen: „Fasse den Text in drei Stichpunkten zusammen. Übernimm Zahlen und Termine exakt. Kennzeichne fehlende Informationen statt sie zu ergänzen.“</p></section>
      <section class="iwl-more"><h2>Finde einen passenden Einstieg</h2>{cards(p_links)}</section></main>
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
    add('/wissen/','KI-Wissen: kostenlose Tools, OpenRouter und lokale KI',
        'Verständliche KI-Ratgeber mit Beispielen und weiterführenden Quellen: kostenlose Tools, OpenRouter und Modelle direkt auf deinem Rechner.',
        '<main class="w iwl"><div class="hero"><h1>KI-Wissen</h1><p>Erst verstehen, dann ausprobieren. Die Ratgeber helfen dir, das richtige Werkzeug zu wählen und Kosten und Datenwege zu prüfen.</p></div>'
        +cards(p_links)+'</main>',[('/wissen/','KI-Wissen')],typ='CollectionPage')
    for p in pillars:
        path='/wissen/'+p['slug']+'/'
        sections=''.join(f'<section id="abschnitt-{i}"><h2>{e(h)}</h2><p>{e(t)}</p></section>' for i,(h,t) in enumerate(p['sections'],1))
        sources=''.join(f'<li><a href="{e(url)}">{e(label)}</a></li>' for label,url in p['sources'] if url.startswith(('https://','/')))
        related=[x for x in p_links if x[0]!=path]+[('/ki-chat/','Zum KI-Labor','Vergleiche drei Antworten an einem Beispiel.')]
        reading=''.join(f'<li><a href="{e(u)}">{e(t)}</a></li>' for u,t,_ in related)
        body=(f'<main class="w iwl"><article class="art iwl-article"><nav aria-label="Brotkrumen"><a href="/">Start</a> / <a href="/wissen/">KI-Wissen</a></nav>'
              f'<h1>{e(p["title"])}</h1><p class="meta">Stand: <time datetime="{STAMP}">7. Dezember 2026</time></p>'
              f'<p class="iwl-answer">{e(p["intro"])}</p>{sections}<section><h2>Quellen</h2><ul>{sources}</ul></section>'
              f'<nav class="iwl-more" aria-label="Weiterlesen"><h2>Weiterlesen</h2><ul>{reading}</ul></nav></article></main>')
        add(path,p['title'],p['description'],body,[('/wissen/','KI-Wissen'),(path,p['label'])],typ='Article',
            extra={'headline':p['title'],'dateModified':STAMP,'datePublished':STAMP,'mainEntityOfPage':base+path})
    hp=out/'index.html'; h=hp.read_text(encoding='utf-8')
    marker='<section class="lead" aria-label="Top-Story">'
    if marker not in h: raise RuntimeError('IW homepage editorial anchor missing')
    h=h.replace(marker,topic_bar()+marker,1)
    labCard=cards([('/ki-chat/','KI ausprobieren','Zusammenfassen, erklären, entwerfen.'),('/wissen/','KI verstehen','Ratgeber mit Beispielen und Primärquellen.'),('/rubriken/','Nach Themen lesen','Modelle, Forschung, Praxis und mehr.')])
    grid_marker='<div class="grid">'
    if grid_marker not in h: raise RuntimeError('IW homepage platform anchor missing')
    hp.write_text(h.replace(grid_marker,'<section class="iwl-more" aria-labelledby="iwl-home"><h2 id="iwl-home">KI-Labor und Ratgeber</h2>'+labCard+'</section>'+grid_marker,1),encoding='utf-8')
    # Existing article URLs, the article sitemap and the newsroom feeds stay untouched.
    nav_rx = re.compile(r'(<nav class="menu" id="menu" aria-label="Hauptnavigation">)(.*?)(</nav>)',re.S)
    for f in out.rglob('*.html'):
        h=f.read_text(encoding='utf-8')
        if not nav_rx.search(h): continue
        def links(m):
            tool = '<a class="l iwl-lab-link" href="/ki-chat/"'+(' aria-current="page"' if f.parent.name=='ki-chat' else '')+'>KI-Labor</a>'
            rub = '<a class="l" href="/rubriken/"'+(' aria-current="page"' if f.parent.name=='rubriken' else '')+'>Rubriken</a>'
            return m[1]+m[2]+rub+tool+m[3]
        h=nav_rx.sub(links,h,count=1)
        if style not in h: h=h.replace('</head>',style+'</head>',1)
        f.write_text(h,encoding='utf-8')
    sitemap=out/'sitemap.xml'; xml=sitemap.read_text(encoding='utf-8')
    additions=''.join(f'<url><loc>{base}{path}</loc><lastmod>{STAMP}</lastmod></url>' for path in paths)
    sitemap.write_text(xml.replace('</urlset>',additions+'</urlset>',1),encoding='utf-8')
    print(f'IW platform: {len(paths)} pages')
