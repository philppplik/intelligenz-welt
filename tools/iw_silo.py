#!/usr/bin/env python3
"""Generische Silo-Sparten von Intelligenz Welt (Intelligenz Lernen, Intelligenz Business).

Gleiches Muster wie Intelligenz Technik und Intelligenz Tools: eigener Hub,
Rubrik-Silos, Pillar-Ratgeber, Feeds, eigener Header/Footer nur auf den
Sparten-Seiten. Artikel rendert tools/articles.py (Sections lernen-*/business-*).
Idempotent, stdlib only.
"""
import datetime
import email.utils
import json
import shutil
from pathlib import Path

from iw_technik import CSS, E, render_blocks
from iw_tools import CHROME_CSS

ROOT = Path(__file__).resolve().parent.parent

LERNEN = {
    'key': 'lernen', 'name': 'Intelligenz Lernen', 'word': 'Lernen', 'path': '/lernen/',
    'hub_title': 'KI lernen: Tutorials, Prompting und Lernstrategien | Intelligenz Lernen',
    'hub_h1': 'KI lernen, Schritt für Schritt',
    'hub_desc': 'Evergreen-Tutorials zu KI-Grundlagen, Prompting, Schule, Studium, Ausbildung und Programmieren, mit Übungen und Quellen statt News.',
    'short': 'Intelligenz Lernen beantwortet die Wie-Frage: wie du KI verstehst, übst und im Alltag, Studium und Beruf richtig einsetzt.',
    'rubrics': [
        ('lernen-ki-grundlagen', 'ki-grundlagen', 'KI-Grundlagen',
         'Was KI ist, wie Sprachmodelle funktionieren und was Begriffe wie Token, Kontextfenster und Halluzination bedeuten, einfach erklärt.',
         ['Was ist ein LLM einfach erklärt', 'Wie funktioniert ChatGPT', 'Was sind Tokens bei KI']),
        ('lernen-prompting', 'prompting', 'Prompting',
         'Gute Prompts schreiben: Rolle, Aufgabe, Kontext und Format, mit Vorlagen und Übungen für Alltag und Beruf.',
         ['Prompt Engineering für Anfänger', 'Gute Prompts schreiben Beispiele', 'Prompt-Vorlagen kopieren']),
        ('lernen-schule-studium', 'schule-studium', 'Schule und Studium',
         'KI in Schule und Studium richtig nutzen: lernen, zusammenfassen, zitieren und kennzeichnen, ohne Täuschung.',
         ['KI im Studium nutzen', 'Mit ChatGPT lernen', 'KI in der Hausarbeit kennzeichnen']),
        ('lernen-ausbildung-beruf', 'ausbildung-beruf', 'Ausbildung und Beruf',
         'KI in Ausbildung und Beruf: Berichtsheft, Präsentationen, Prüfungsvorbereitung und Büro-Workflows.',
         ['KI in der Ausbildung nutzen', 'Berichtsheft mit KI formulieren', 'KI-Workflows für den Büroalltag']),
        ('lernen-kreativ', 'kreativ-lernen', 'Kreativ lernen',
         'Bild-, Video- und Musik-KI lernen: Prompts, Parameter, Stilrichtungen und Nutzungsrechte.',
         ['Midjourney Prompts lernen', 'KI-Bilder besser prompten', 'Musik mit KI erstellen lernen']),
        ('lernen-programmieren', 'programmieren-lernen', 'Programmieren lernen',
         'Programmieren lernen mit KI: Code erklären lassen, Fehler verstehen und eigene Projekte bauen, statt nur zu kopieren.',
         ['Programmieren lernen mit KI', 'Python lernen mit ChatGPT', 'Code erklären lassen']),
    ],
}

BUSINESS = {
    'key': 'business', 'name': 'Intelligenz Business', 'word': 'Business', 'path': '/business/',
    'hub_title': 'KI im Unternehmen: Einführung, Workflows, EU AI Act | Intelligenz Business',
    'hub_h1': 'KI im Unternehmen, ohne Hype',
    'hub_desc': 'Einführung, Automatisierung, Marketing, Agenturen, Recht und Kosten: KI im Unternehmen mit Abläufen, Regeln und Quellen.',
    'short': 'Intelligenz Business beantwortet die Umsetzungsfrage: welcher Ablauf, welche Reihenfolge, welche Regeln im Unternehmen.',
    'rubrics': [
        ('business-bueroalltag', 'bueroalltag', 'KI im Büroalltag',
         'ChatGPT und Copilot im Büro: Aufgaben, die sich lohnen, Datenschutz und klare Team-Regeln.',
         ['ChatGPT im Büro nutzen', 'KI für E-Mails und Protokolle', 'Copilot im Unternehmen']),
        ('business-automatisierung', 'automatisierung', 'Automatisierung und Workflows',
         'Workflows mit Make, n8n und Zapier automatisieren: Kosten, Fehlerbehandlung und sinnvolle erste Prozesse.',
         ['Workflows automatisieren mit Make', 'n8n oder Make Vergleich', 'Prozesse mit KI automatisieren']),
        ('business-marketing-vertrieb', 'marketing-vertrieb', 'Marketing und Vertrieb',
         'KI-Marketing für kleine Teams: Inhalte, SEO und Social Media mit Qualitätsregeln statt Massenproduktion.',
         ['KI-Marketing für kleine Teams', 'SEO mit KI ohne Abstrafung', 'Social Media mit KI planen']),
        ('business-agenturen-kreativ', 'agenturen-kreativ', 'Agenturen und Kreativteams',
         'KI in Agenturen und Kreativteams: Workflows, Kundenkommunikation, Nutzungsrechte und Kennzeichnung.',
         ['KI in Agenturen einsetzen', 'Nutzungsrechte KI-Bilder Kunden', 'KI-Kennzeichnung Werbung']),
        ('business-recht-datenschutz', 'recht-datenschutz', 'Recht, Datenschutz und EU AI Act',
         'EU AI Act, Datenschutz und KI-Richtlinien für Mitarbeiter, verständlich erklärt und ohne Rechtsberatung.',
         ['EU AI Act für Unternehmen', 'KI-Richtlinie für Mitarbeiter Vorlage', 'Datenschutz bei ChatGPT im Betrieb']),
        ('business-strategie-einfuehrung', 'strategie-einfuehrung', 'Strategie, Kosten und Einführung',
         'KI im Unternehmen einführen: Reihenfolge, Kosten, Lizenzmodelle und ehrliche Erwartungen.',
         ['KI im Unternehmen einführen', 'KI-Kosten im Unternehmen berechnen', 'KI-Strategie Mittelstand']),
    ],
}


def org(cfg, base):
    return {'@type': 'Organization', '@id': base + cfg['path'] + '#org', 'name': cfg['name'],
            'url': base + cfg['path'], 'parentOrganization': {'@type': 'Organization', 'name': 'Intelligenz Welt', 'url': base + '/'}}


def load_articles(cfg, root):
    sections = {s for s, *_ in cfg['rubrics']}
    arts = []
    d = Path(root) / 'content' / 'articles'
    if d.is_dir():
        for f in sorted(d.glob('*.json')):
            try:
                a = json.loads(f.read_text(encoding='utf-8'))
            except Exception:
                continue
            if a.get('section') in sections:
                a['_slug'] = f.stem
                arts.append(a)
    arts.sort(key=lambda a: a.get('published', ''), reverse=True)
    return arts


def load_pillars(cfg, root):
    d = Path(root) / 'content' / (cfg['key'] + '-pillars')
    out = []
    if d.is_dir():
        for f in sorted(d.glob('*.json')):
            try:
                out.append(json.loads(f.read_text(encoding='utf-8')))
            except Exception as e:
                print('iw_silo: pillar %s skipped: %s' % (f.name, e))
    return out


def pillar_cards(cfg, pillars, rubric_slug=None):
    sel = [x for x in pillars if rubric_slug is None or x.get('rubric_slug') == rubric_slug]
    if not sel:
        return ''
    cards = ''.join(
        '<a class="it-acard" href="%s%s/"><img src="/assets/editorial/%s-pillars/%s" width="800" height="450" alt="%s" loading="lazy" decoding="async">'
        '<div class="cb"><span class="it-tag">Ratgeber</span><h3>%s</h3><p>%s</p></div></a>'
        % (cfg['path'], x['slug'], cfg['key'], E(x['sections'][0]['image']['file'].replace('.jpg', '-800.jpg')),
           E(x['sections'][0]['image']['alt']), E(x['title']), E(x['dek'])) for x in sel)
    return '<div class="it-cards">%s</div>' % cards


def article_list(cfg, arts):
    labels = {s: l for s, _r, l, *_ in cfg['rubrics']}
    slugs = {s: r for s, r, *_ in cfg['rubrics']}
    if not arts:
        return '<p>Die ersten Artikel dieser Rubrik erscheinen in Kürze.</p>'
    cards = ''
    for a in arts[:12]:
        hero = a.get('hero') or {}
        img = ''
        if hero.get('file'):
            img = ('<img src="/assets/editorial/%s" width="800" height="450" alt="%s" loading="lazy" decoding="async">'
                   % (E(hero['file'].replace('.jpg', '-800.jpg')), E(hero.get('alt', a['title']))))
        cards += ('<a class="it-acard" href="%s%s/%s/">%s<div class="cb"><span class="it-tag">%s</span><h3>%s</h3><p>%s</p></div></a>'
                  % (cfg['path'], slugs[a['section']], a['_slug'], img,
                     E(labels.get(a['section'], cfg['name'])), E(a['title']), E(a.get('dek', ''))))
    return '<div class="it-cards">%s</div>' % cards


def rubric_cards(cfg):
    return '<div class="it-grid">' + ''.join(
        '<section class="it-card"><h2><a href="%s%s/">%s</a></h2><p>%s</p><ul>%s</ul></section>'
        % (cfg['path'], slug, E(label), E(desc), ''.join('<li>%s</li>' % E(t) for t in topics))
        for _s, slug, label, desc, topics in cfg['rubrics']) + '</div>'


def hub_body(cfg, arts, pillars):
    return (CSS + '<main class="w"><div class="hero"><h1>%s</h1><p>%s</p></div>'
            '<p class="it-answer"><strong>Kurz gesagt:</strong> %s '
            'Bei KI-Nachrichten geht es zurück auf <a href="/">Intelligenz Welt</a>.</p>'
            % (E(cfg['hub_h1']), E(cfg['hub_desc']), E(cfg['short']))
            + rubric_cards(cfg)
            + ('<h2>Ratgeber</h2>' + pillar_cards(cfg, pillars) if pillars else '')
            + '<h2>Neueste Artikel</h2>' + article_list(cfg, arts)
            + '<p><a href="%sfeed.xml">RSS-Feed von %s</a> · '
              '<a href="/presse/intelligenz-%s/">Pressekit</a> · '
              '<a href="/redaktion/">Redaktionelle Grundsätze</a></p></main>'
            % (cfg['path'], E(cfg['name']), cfg['key']))


def rubric_body(cfg, slug, label, desc, topics, arts, pillars):
    faq = [
        ('Was finde ich in der Rubrik %s?' % label, desc),
        ('Wie aktuell sind die Inhalte?', 'Jeder Ratgeber nennt seine Quellen mit Abrufdatum. Bei Preisen und Regeln ist immer die offizielle Seite des Anbieters oder der Behörde maßgeblich.'),
        ('Gibt es bezahlte Platzierungen?', 'Nein. Die Inhalte sind redaktionell. Sollte sich das ändern, wird es gekennzeichnet.'),
    ]
    faq_html = ''.join('<h3>%s</h3><p>%s</p>' % (E(q), E(a)) for q, a in faq)
    others = ''.join('<li><a href="%s%s/">%s</a></li>' % (cfg['path'], s, E(l))
                     for _sec, s, l, _d, _t in cfg['rubrics'] if s != slug)
    pcards = pillar_cards(cfg, pillars, slug)
    body = (CSS + '<main class="w"><nav aria-label="Brotkrumen"><a href="%s">%s</a> / %s</nav>'
            '<div class="hero"><h1>%s</h1><p>%s</p></div>'
            '<p class="it-answer"><strong>Kurz gesagt:</strong> %s</p>'
            '<h2>Typische Fragen</h2><ul>%s</ul>'
            % (cfg['path'], E(cfg['name']), E(label), E(label), E(desc), E(desc),
               ''.join('<li>%s</li>' % E(t) for t in topics))
            + ('<h2>Ratgeber</h2>' + pcards if pcards else '')
            + '<h2>Artikel</h2>' + article_list(cfg, arts)
            + '<h2>Häufige Fragen</h2>' + faq_html
            + '<h2>Weitere Rubriken</h2><ul>' + others + '</ul>'
            + '<p><a href="%s%s/feed.xml">RSS-Feed dieser Rubrik</a> · '
              '<a href="%s">Alle Rubriken</a></p></main>' % (cfg['path'], slug, cfg['path']))
    return body, faq


def pillar_body(cfg, x, pillars):
    labels = {s: l for s, _r, l, *_ in cfg['rubrics']}
    toc = ''.join('<li><a href="#%s">%s</a></li>' % (E(s['id']), E(s['heading'])) for s in x['sections'])
    secs = ''
    for i, sec in enumerate(x['sections']):
        img = sec['image']
        secs += ('<section id="%s"><h2>%s</h2>'
                 '<figure class="it-fig"><img src="/assets/editorial/%s-pillars/%s" srcset="/assets/editorial/%s-pillars/%s 800w, /assets/editorial/%s-pillars/%s 1600w" '
                 'sizes="(max-width:800px) 100vw, 900px" width="1600" height="900" alt="%s" loading="%s" decoding="async">'
                 '<figcaption>%s · %s (KI-generiert)</figcaption></figure>%s</section>'
                 % (E(sec['id']), E(sec['heading']), cfg['key'], E(img['file']), cfg['key'],
                    E(img['file'].replace('.jpg', '-800.jpg')), cfg['key'], E(img['file']),
                    E(img['alt']), 'eager' if i == 0 else 'lazy', E(img['caption']),
                    E(cfg['name']), render_blocks(sec['blocks'])))
    faq_html = ''.join('<h3>%s</h3><p>%s</p>' % (E(q['question']), E(q['answer'])) for q in x['faq'])
    others = [o for o in pillars if o['slug'] != x['slug']]
    sources = ''.join('<li><a href="%s" rel="noopener">%s</a> (abgerufen %s)</li>'
                      % (E(s['url']), E(s['title']), E(s.get('accessed', ''))) for s in x['sources'])
    return (CSS + '<main class="w"><nav aria-label="Brotkrumen"><a href="%s">%s</a> / '
            '<a href="%s%s/">%s</a> / Ratgeber</nav>'
            % (cfg['path'], E(cfg['name']), cfg['path'], E(x['rubric_slug']),
               E(labels.get(x['section'], 'Ratgeber')))
            + '<div class="hero"><h1>%s</h1><p>%s</p></div>'
            '<p class="it-answer"><strong>Kurz gesagt:</strong> %s</p>'
            '<div class="it-take"><strong>Das Wichtigste</strong><ul>%s</ul></div>'
            '<nav class="it-toc" aria-label="Inhaltsverzeichnis"><strong>Inhalt</strong><ol>%s</ol></nav>'
            '%s<h2>Häufige Fragen</h2>%s'
            % (E(x['title']), E(x['dek']), E(x['short_answer']),
               ''.join('<li>%s</li>' % E(t) for t in x['key_takeaways']), toc, secs, faq_html)
            + '<h2>Weitere Ratgeber</h2>' + pillar_cards(cfg, others)
            + '<h2>Quellen</h2><ul>%s</ul>' % sources
            + '<p class="it-meta">Redaktion %s, ein Teil von <a href="/">Intelligenz Welt</a> · '
              '<a href="%sfeed.xml">RSS-Feed</a> · <a href="/redaktion/">Redaktionelle Grundsätze</a></p></main>'
            % (E(cfg['name']), cfg['path']))


def header(cfg, current=None):
    current = current or cfg['path']
    items = [(cfg['path'], 'Übersicht')] + [(cfg['path'] + slug + '/', label)
                                           for _s, slug, label, _d, _t in cfg['rubrics']]
    nav = ''.join('<a href="%s"%s>%s</a>' % (h, ' class="on" aria-current="page"' if current == h else '', E(t))
                  for h, t in items)
    return (CHROME_CSS + '<header class="ito-head"><div class="w"><div class="top">'
            '<a class="ito-brand" href="%s" aria-label="%s, von Intelligenz Welt">'
            '<img src="/assets/branding/logo.svg" alt="" width="58" height="58">'
            '<span><span class="ito-word">Intelligenz <b>%s</b></span>'
            '<span class="ito-from" style="display:block">von Intelligenz Welt</span></span></a>'
            '<span class="sp"></span>'
            '<form class="ito-search" action="/suche/" method="get" role="search">'
            '<label class="sr" for="ito-q-%s">%s durchsuchen</label>'
            '<input id="ito-q-%s" name="q" type="search" placeholder="Suche …">'
            '<button type="submit">Suchen</button></form>'
            '<a class="ito-iwlink" href="/">Zu Intelligenz Welt →</a></div>'
            '<nav class="ito-mainnav" aria-label="Rubriken von %s">%s</nav>'
            '</div></header>'
            % (cfg['path'], E(cfg['name']), E(cfg['word']), cfg['key'], E(cfg['name']),
               cfg['key'], E(cfg['name']), nav))


def footer(cfg, pillars=()):
    year = datetime.datetime.now().year
    rubrics = ''.join('<a href="%s%s/">%s</a>' % (cfg['path'], slug, E(label))
                      for _s, slug, label, _d, _t in cfg['rubrics'])
    guides = ''.join('<a href="%s%s/">%s</a>' % (cfg['path'], x['slug'], E(x['title'].split(':')[0]))
                     for x in pillars[:6])
    return ('<footer class="ito-foot"><div class="w"><div class="cols"><div>'
            '<a class="brand" href="%s" aria-label="%s, von Intelligenz Welt">'
            '<img src="/assets/branding/logo.svg" alt="" width="52" height="52">'
            '<span><span class="word">Intelligenz <b>%s</b></span>'
            '<span class="from" style="display:block">von Intelligenz Welt</span></span></a>'
            '<p style="line-height:1.6;max-width:340px">%s</p></div>'
            '<div><h4>Rubriken</h4>%s</div>'
            '<div><h4>Ratgeber</h4>%s</div>'
            '<div><h4>Mehr</h4><a href="/">Intelligenz Welt</a><a href="/technik/">Intelligenz Technik</a>'
            '<a href="/tools/">Intelligenz Tools</a><a href="/lernen/">Intelligenz Lernen</a>'
            '<a href="/business/">Intelligenz Business</a>'
            '<a href="%sfeed.xml">RSS-Feed</a><a href="/presse/intelligenz-%s/">Pressekit</a>'
            '<a href="/redaktion/">Redaktion</a><a href="/kontakt/">Kontakt</a>'
            '<a href="/impressum/">Impressum</a><a href="/datenschutz/">Datenschutz</a>'
            '<button type="button" class="iw-consent-open" data-iw-consent-open>Datenschutzeinstellungen</button>'
            '<span id="iw-consent-status" class="sr" role="status"></span></div>'
            '</div><div class="base"><span>© %d %s · von Intelligenz Welt</span>'
            '<span>Herausgeber: <a href="/redakteur/philipp-paulik/" rel="author">Philipp Paulik</a></span></div>'
            '</div></footer>'
            % (cfg['path'], E(cfg['name']), E(cfg['word']), E(cfg['hub_desc']), rubrics, guides,
               cfg['path'], cfg['key'], year, E(cfg['name'])))


def apply_chrome(cfg, out, pillars):
    base_dir = Path(out) / cfg['key']
    if not base_dir.is_dir():
        return 0
    n = 0
    for f in base_dir.rglob('*.html'):
        rel = '/' + f.relative_to(out).as_posix().replace('index.html', '')
        t = f.read_text(encoding='utf-8')
        i = t.find('<header')
        j = t.find('</header>', i)
        if i < 0 or j < 0:
            continue
        current = cfg['path']
        for _s, slug, _l, _d, _t in cfg['rubrics']:
            if rel.startswith(cfg['path'] + slug + '/'):
                current = cfg['path'] + slug + '/'
        t = t[:i] + header(cfg, current) + t[j + len('</header>'):]
        k = t.rfind('<footer')
        m = t.find('</footer>', k)
        if k >= 0 and m >= 0:
            t = t[:k] + footer(cfg, pillars) + t[m + len('</footer>'):]
        t = t.replace('<meta property="og:site_name" content="Intelligenz Welt">',
                      '<meta property="og:site_name" content="%s">' % cfg['name'], 1)
        t = t.replace('<link rel="alternate" type="application/rss+xml" title="Intelligenz Welt" href="/feed.xml">',
                      '<link rel="alternate" type="application/rss+xml" title="%s" href="%sfeed.xml">'
                      % (cfg['name'], cfg['path']), 1)
        f.write_text(t, encoding='utf-8')
        n += 1
    return n


def feed_xml(cfg, base, title, path, arts):
    slugs = {s: r for s, r, *_ in cfg['rubrics']}
    items = ''
    for a in arts[:30]:
        pub = a.get('published', '')
        try:
            pub = email.utils.format_datetime(datetime.datetime.fromisoformat(pub.replace('Z', '+00:00')))
        except Exception:
            pass
        url = '%s%s%s/%s/' % (base, cfg['path'], slugs[a['section']], a['_slug'])
        items += ('<item><title>%s</title><link>%s</link><guid>%s</guid><description>%s</description><pubDate>%s</pubDate></item>'
                  % (E(a['title']), url, url, E(a.get('dek', '')), E(pub)))
    return ('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>%s</title>'
            '<link>%s%s</link><description>%s</description><language>de</language>%s</channel></rss>'
            % (E(title), base, path, E(cfg['hub_desc']), items))


def patch_sitemap(cfg, out, base, paths, pillars):
    sm = Path(out) / 'sitemap.xml'
    if not sm.exists():
        return
    x = sm.read_text(encoding='utf-8')
    if 'xmlns:image' not in x:
        x = x.replace('<urlset ', '<urlset xmlns:image="http://www.google.com/schemas/sitemap-image/1.1" ', 1)
    add = ''
    for p in paths:
        if '<loc>%s%s</loc>' % (base, p) not in x:
            add += '<url><loc>%s%s</loc></url>' % (base, p)
    for pil in pillars:
        url = '%s%s%s/' % (base, cfg['path'], pil['slug'])
        if '<loc>%s</loc>' % url in x:
            continue
        imgs = ''.join('<image:image><image:loc>%s/assets/editorial/%s-pillars/%s</image:loc>'
                       '<image:title>%s</image:title><image:caption>%s</image:caption></image:image>'
                       % (base, cfg['key'], E(sec['image']['file']), E(sec['image']['alt']),
                          E(sec['image']['caption'])) for sec in pil['sections'])
        add += '<url><loc>%s</loc>%s</url>' % (url, imgs)
    if add:
        sm.write_text(x.replace('</urlset>', add + '</urlset>', 1), encoding='utf-8')


def emit(cfg, page, out, base, root=None):
    root = Path(root) if root else ROOT
    out = Path(out)
    arts = load_articles(cfg, root)
    pillars = load_pillars(cfg, root)
    labels = {s: l for s, _r, l, *_ in cfg['rubrics']}
    paths = []
    ld = {'@context': 'https://schema.org', '@graph': [
        org(cfg, base),
        {'@type': 'CollectionPage', 'name': cfg['name'], 'url': base + cfg['path'],
         'description': cfg['hub_desc'], 'inLanguage': 'de',
         'isPartOf': {'@type': 'WebSite', 'name': 'Intelligenz Welt', 'url': base + '/'}}]}
    paths.append(page(cfg['path'], cfg['hub_title'], cfg['hub_desc'][:160],
                      hub_body(cfg, arts, pillars), ld))
    for section, slug, label, desc, topics in cfg['rubrics']:
        sub = [a for a in arts if a['section'] == section]
        body, faq = rubric_body(cfg, slug, label, desc, topics, sub, pillars)
        ld = {'@context': 'https://schema.org', '@graph': [
            org(cfg, base),
            {'@type': 'CollectionPage', 'name': label + ' | ' + cfg['name'],
             'url': '%s%s%s/' % (base, cfg['path'], slug), 'description': desc, 'inLanguage': 'de'},
            {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q,
             'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]},
            {'@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': cfg['name'], 'item': base + cfg['path']},
                {'@type': 'ListItem', 'position': 2, 'name': label,
                 'item': '%s%s%s/' % (base, cfg['path'], slug)}]}]}
        paths.append(page(cfg['path'] + slug + '/', '%s | %s' % (label, cfg['name']),
                          desc[:160], body, ld))
        d = out / cfg['key'] / slug
        d.mkdir(parents=True, exist_ok=True)
        (d / 'feed.xml').write_text(feed_xml(cfg, base, cfg['name'] + ': ' + label,
                                             cfg['path'] + slug + '/', sub), encoding='utf-8')
    for pil in pillars:
        ld = {'@context': 'https://schema.org', '@graph': [
            {'@type': 'Article', 'headline': pil['title'], 'description': pil['dek'],
             'url': '%s%s%s/' % (base, cfg['path'], pil['slug']), 'inLanguage': 'de',
             'publisher': org(cfg, base),
             'author': {'@type': 'Person', '@id': 'https://philipp-paulik.de/#person', 'name': 'Philipp Paulik'},
             'image': [{'@type': 'ImageObject',
                        'url': '%s/assets/editorial/%s-pillars/%s' % (base, cfg['key'], s['image']['file']),
                        'width': 1600, 'height': 900, 'caption': s['image']['caption']}
                       for s in pil['sections']],
             'citation': [s['url'] for s in pil['sources']]},
            {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q['question'],
             'acceptedAnswer': {'@type': 'Answer', 'text': q['answer']}} for q in pil['faq']]},
            {'@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': cfg['name'], 'item': base + cfg['path']},
                {'@type': 'ListItem', 'position': 2, 'name': labels.get(pil['section'], 'Ratgeber'),
                 'item': '%s%s%s/' % (base, cfg['path'], pil['rubric_slug'])},
                {'@type': 'ListItem', 'position': 3, 'name': pil['title'],
                 'item': '%s%s%s/' % (base, cfg['path'], pil['slug'])}]}]}
        paths.append(page(cfg['path'] + pil['slug'] + '/', pil['title'] + ' | ' + cfg['name'],
                          pil['dek'], pillar_body(cfg, pil, pillars), ld, typ='article'))
    press = (CSS + '<main class="w"><nav aria-label="Brotkrumen"><a href="/presse/">Presse</a> / %s</nav>'
             '<div class="hero"><h1>Pressekit %s</h1><p>%s</p></div>'
             '<p class="it-answer"><strong>Kurz gesagt:</strong> %s</p>'
             '<h2>Logo und Farben</h2><p>Wortmarke: Intelligenz <strong>%s</strong>, darunter „von Intelligenz Welt“. '
             'Farben: Tiefblau #093A6A, IW-Blau #3888D8, Hellblau #BFE3F5, Tintenblau #0F2337. '
             'Logo nicht verzerren oder umfärben, Schutzzone einhalten.</p>'
             '<h2>Kontakt</h2><p>Herausgeber: <a href="/redakteur/philipp-paulik/" rel="author">Philipp Paulik</a>, '
             'Media- und Webdesigner, KI-Experte und Stratege, Buchautor. Kontakt über die '
             '<a href="/kontakt/">Kontaktseite</a>.</p></main>'
             % (E(cfg['name']), E(cfg['name']), E(cfg['hub_desc']), E(cfg['short']), E(cfg['word'])))
    ld = {'@context': 'https://schema.org', '@graph': [org(cfg, base),
          {'@type': 'AboutPage', 'name': 'Pressekit ' + cfg['name'],
           'url': base + '/presse/intelligenz-%s/' % cfg['key'], 'inLanguage': 'de'}]}
    paths.append(page('/presse/intelligenz-%s/' % cfg['key'],
                      'Pressekit %s | Intelligenz Welt' % cfg['name'],
                      ('Pressekit von %s: Boilerplate, Logo, Farben und Kontakt.' % cfg['name'])[:160],
                      press, ld))
    (out / cfg['key']).mkdir(parents=True, exist_ok=True)
    (out / cfg['key'] / 'feed.xml').write_text(
        feed_xml(cfg, base, cfg['name'], cfg['path'], arts), encoding='utf-8')
    src = root / 'content' / 'images' / (cfg['key'] + '-pillars')
    if src.is_dir():
        dst = out / 'assets' / 'editorial' / (cfg['key'] + '-pillars')
        dst.mkdir(parents=True, exist_ok=True)
        for f in src.iterdir():
            if f.is_file():
                shutil.copy(f, dst / f.name)
    patch_sitemap(cfg, out, base,
                  [cfg['path']] + [cfg['path'] + slug + '/' for _s, slug, *_ in cfg['rubrics']],
                  pillars)
    chrome_pages = apply_chrome(cfg, out, pillars)
    print('iw_silo %s: chrome on %d pages' % (cfg['key'], chrome_pages))
    print('iw_silo %s: %d pages, %d articles, %d pillars' % (cfg['key'], len(paths), len(arts), len(pillars)))
    return paths
