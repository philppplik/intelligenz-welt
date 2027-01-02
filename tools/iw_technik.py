#!/usr/bin/env python3
"""Intelligenz Technik: ComputerWissen-Sparte von Intelligenz Welt.

Erzeugt /technik/ mit fuenf Rubrik-Hubs, /technik/feed.xml plus Rubrik-Feeds
und die Pressekits /presse/, /presse/intelligenz-welt/ und
/presse/intelligenz-technik/. Technik-Artikel selbst rendert tools/articles.py
(Sections technik-*, URLs /technik/<rubrik>/<slug>/); hier werden sie nur
gelistet. Einbindung in site/build.py nach build_glossar:

    from iw_technik import emit as emit_technik
    emit_technik(page, OUT, BASE)

Idempotent, stdlib only. Haengt URLs an sitemap.xml und llms.txt.
"""
import datetime
import email.utils
import html
import json
import os
import re
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E = lambda s: html.escape(str(s or ''), quote=True)

RUBRICS = [
    ('technik-betriebssysteme', 'betriebssysteme', 'Betriebssysteme',
     'Windows und Linux verständlich erklärt: Updates, versteckte Funktionen, Fehlerbehebung, Systembeschleunigung und der Umstieg von älteren Systemen.',
     ['Windows-Update hängt oder schlägt fehl', 'PC startet langsam: Ursachen und Abhilfe', 'Von Windows 10 auf Windows 11 oder Linux wechseln']),
    ('technik-software-office', 'software-office', 'Software und Office',
     'Anleitungen, kostenlose Alternativen, Browser und Tools für Alltag und Büro, Schritt für Schritt und ohne Fachchinesisch.',
     ['Kostenlose Office-Alternativen im Vergleich', 'Browser schneller und sicherer einstellen', 'PDFs bearbeiten ohne teure Software']),
    ('technik-sicherheit-datenschutz', 'sicherheit-datenschutz', 'Sicherheit und Datenschutz',
     'Warnungen vor aktuellen Phishing-Mails und Betrugsmaschen, Kaufberatung für Antiviren-Programme und Passwort-Manager, Tipps zur Datensicherung.',
     ['Phishing-Mails erkennen und richtig reagieren', 'Passwort-Manager einrichten', 'Backup-Strategie für Zuhause']),
    ('technik-smartphones-tablets', 'smartphones-tablets', 'Smartphones und Tablets',
     'Mobiles Arbeiten, Android und iOS, App-Empfehlungen, WhatsApp-Tricks, Speicherplatz freimachen und Synchronisation mit dem PC.',
     ['WhatsApp-Tricks, die wirklich helfen', 'Speicherplatz auf dem Handy freimachen', 'Handy und PC synchron halten']),
    ('technik-hardware-heimnetz', 'hardware-heimnetz', 'Hardware, Internet und Heimnetz',
     'Geräte, Verbindung ins Netz, Schritt-für-Schritt-Hilfen für WLAN-Router wie die FRITZ!Box, Drucker-Probleme, Kaufberatung für Laptops und Monitore, Smart-Home-Grundlagen.',
     ['FRITZ!Box einrichten und WLAN verbessern', 'Drucker druckt nicht: Checkliste', 'Laptop-Kaufberatung nach Budget']),
]
SECTION_RUBRIC = {s: r for s, r, *_ in RUBRICS}

CSS = ('<style>.it-hero{display:flex;gap:28px;align-items:center;flex-wrap:wrap}.it-hero img{width:150px;height:150px}'
       '.it-sub{color:var(--mut);font-size:15px;margin:4px 0 0}.it-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px;margin:24px 0}'
       '.it-card{border:1px solid rgba(15,35,55,.09);border-radius:14px;padding:20px;background:#fff}.it-card h2,.it-card h3{margin:0 0 8px;font-size:20px}'
       '.it-card p{color:var(--mut);margin:0 0 10px}.it-card ul{margin:8px 0 0;padding-left:18px;color:var(--mut)}'
       '.it-list{list-style:none;margin:0;padding:0}.it-list li{padding:14px 0;border-bottom:1px solid rgba(15,35,55,.09)}'
       '.it-list a{font-weight:700;font-size:17px}.it-list p{color:var(--mut);margin:4px 0}.it-meta{font-size:13px;color:var(--mut)}'
       '.it-answer{background:#eef6fd;border:1px solid rgba(15,35,55,.09);border-radius:12px;padding:16px 18px}'
       '.it-dl{display:flex;flex-wrap:wrap;gap:10px;margin:16px 0}.it-dl a{border:1px solid rgba(15,35,55,.14);border-radius:10px;padding:9px 14px;font-weight:600}'
       '.it-logo{max-width:520px;width:100%;height:auto}.it-dark{background:#093A6A;border-radius:14px;padding:22px}.it-dark img{max-width:520px;width:100%}'
       'table.it-colors{border-collapse:collapse}table.it-colors td{padding:8px 14px 8px 0}.it-sw{display:inline-block;width:22px;height:22px;border-radius:6px;vertical-align:-5px;margin-right:8px}'
       '.it-nav{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 6px}.it-nav a{font-size:14px;font-weight:600;padding:8px 15px;border:1px solid rgba(15,35,55,.1);border-radius:999px;background:#fff}'
       '.it-nav a:hover{border-color:#3888D8;color:#093A6A}.it-nav a.on{background:#093A6A;color:#fff;border-color:#093A6A}'
       '.it-cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:20px;margin:20px 0}'
       '.it-acard{display:block;border:1px solid rgba(15,35,55,.09);border-radius:16px;overflow:hidden;background:#fff;transition:box-shadow .15s,transform .15s}'
       '.it-acard:hover{box-shadow:0 10px 30px rgba(9,58,106,.14);transform:translateY(-2px)}'
       '.it-acard img{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;background:#eef6fd}'
       '.it-acard .cb{padding:16px 18px 18px}.it-acard h3{margin:6px 0 6px;font-size:18px;line-height:1.3}'
       '.it-acard p{color:var(--mut);margin:0;font-size:14px;line-height:1.5}'
       '.it-tag{display:inline-block;font-size:12px;font-weight:700;color:#093A6A;background:#e3effb;padding:2px 9px;border-radius:999px}'
       '@media(max-width:800px){.it-cards{grid-template-columns:1fr}.it-hero img{width:96px;height:96px}}</style>')


def load_tech_articles(root=ROOT, now=None):
    now = now or datetime.datetime.now(datetime.timezone.utc)
    arts = []
    for p in sorted((Path(root) / 'content' / 'articles').glob('*.json')):
        try:
            a = json.loads(p.read_text(encoding='utf-8'))
        except Exception:
            continue
        if a.get('section') not in SECTION_RUBRIC:
            continue
        try:
            pub = datetime.datetime.fromisoformat(a['published'])
        except Exception:
            continue
        if pub > now:
            continue
        a['_pub'] = pub
        arts.append(a)
    return sorted(arts, key=lambda a: a['_pub'], reverse=True)


def article_path(a):
    return '/technik/%s/%s/' % (SECTION_RUBRIC[a['section']], a['slug'])


def breadcrumb(base, parts):
    entries = [('/', 'Intelligenz Welt')] + parts
    return {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i, 'name': label, 'item': base + path}
        for i, (path, label) in enumerate(entries, 1)]}


def tech_org(base):
    return {'@type': 'NewsMediaOrganization', '@id': base + '/technik/#org', 'name': 'Intelligenz Technik',
            'url': base + '/technik/',
            'logo': {'@type': 'ImageObject', 'url': base + '/assets/branding/technik/signet-color-512.png', 'width': 512, 'height': 512},
            'parentOrganization': {'@id': base + '/#org'},
            'description': 'ComputerWissen-Sparte von Intelligenz Welt: Windows, Linux, Software, Sicherheit, Smartphones, Hardware und Heimnetz.',
            'publishingPrinciples': base + '/redaktion/', 'correctionsPolicy': base + '/korrekturen/'}


RUBRIC_LABEL = {s: label for s, _slug, label, _d, _t in RUBRICS}


def rubric_nav(current=None):
    links = ['<a href="/technik/"%s>Übersicht</a>' % (' class="on" aria-current="page"' if current is None else '')]
    for _s, slug, label, _d, _t in RUBRICS:
        links.append('<a href="/technik/%s/"%s>%s</a>' % (
            slug, ' class="on" aria-current="page"' if current == slug else '', E(label)))
    return '<nav class="it-nav" aria-label="Rubriken von Intelligenz Technik">%s</nav>' % ''.join(links)


def article_list(arts):
    if not arts:
        return '<p>Noch keine Artikel. Die ersten Beiträge erscheinen in Kürze.</p>'
    cards = ''.join(
        '<a class="it-acard" href="%s"><img src="/assets/editorial/%s-800.jpg" width="800" height="450" alt="%s" loading="lazy" decoding="async">'
        '<div class="cb"><span class="it-tag">%s</span><h3>%s</h3><p>%s</p>'
        '<p class="it-meta" style="margin-top:8px">%s · Philipp Paulik</p></div></a>'
        % (article_path(a), a['slug'], E((a.get('hero') or {}).get('alt') or a['title']),
           E(RUBRIC_LABEL.get(a['section'], 'Intelligenz Technik')), E(a['title']), E(a['dek']),
           a['_pub'].strftime('%d.%m.%Y')) for a in arts)
    return '<div class="it-cards">%s</div>' % cards


def rubric_cards():
    return '<div class="it-grid">' + ''.join(
        '<section class="it-card"><h2><a href="/technik/%s/">%s</a></h2><p>%s</p><ul>%s</ul></section>'
        % (slug, E(label), E(desc), ''.join('<li>%s</li>' % E(t) for t in topics))
        for _s, slug, label, desc, topics in RUBRICS) + '</div>'


def hub_body(arts):
    latest = article_list(arts[:12])
    return (CSS + '<main class="w"><div class="hero it-hero">'
            '<img src="/assets/branding/technik/signet-color.svg" alt="Signet von Intelligenz Technik" width="150" height="150">'
            '<div><h1>Intelligenz Technik</h1><p class="it-sub">ein Teil von Intelligenz Welt</p>'
            '<p>ComputerWissen ohne Fachchinesisch: Windows, Linux, Software, Sicherheit, Smartphones, Hardware und Heimnetz. '
            'Anleitungen, Warnungen und Kaufberatungen mit Quellen und klaren Schritten.</p></div></div>'
            + rubric_nav() +
            '<p class="it-answer"><strong>Kurz gesagt:</strong> Intelligenz Technik beantwortet die Fragen, die am PC, Handy und Router wirklich auftauchen, '
            'und verlinkt bei KI-Themen zurück auf <a href="/">Intelligenz Welt</a>.</p>'
            + rubric_cards() +
            '<h2>Neueste Artikel</h2>' + latest +
            '<p><a href="/technik/feed.xml">RSS-Feed von Intelligenz Technik</a> · <a href="/presse/intelligenz-technik/">Pressekit</a> · '
            '<a href="/redaktion/">Redaktionelle Grundsätze</a></p></main>')


def rubric_body(section, slug, label, desc, topics, arts):
    faq = [
        ('Was finde ich in der Rubrik %s?' % label, desc),
        ('Wie oft erscheinen neue Artikel?', 'Intelligenz Technik veröffentlicht täglich acht Beiträge über alle fünf Rubriken. Jede Rubrik bekommt regelmäßig neue Anleitungen, Warnungen oder Kaufberatungen.'),
        ('Sind die Anleitungen geprüft?', 'Jeder Artikel nennt seine Quellen, Voraussetzungen und Risiken. Warnungen erscheinen nur mit belegter Grundlage und konkreten Schutzschritten.'),
    ]
    faq_html = ''.join('<h3>%s</h3><p>%s</p>' % (E(q), E(a)) for q, a in faq)
    others = ''.join('<li><a href="/technik/%s/">%s</a></li>' % (s, E(l)) for _sec, s, l, _d, _t in RUBRICS if s != slug)
    return (CSS + ('<main class="w"><nav aria-label="Brotkrumen"><a href="/technik/">Intelligenz Technik</a> / %s</nav>' % E(label)) + rubric_nav(slug) +
            ('<div class="hero"><h1>%s</h1><p>%s</p></div>'
            '<p class="it-answer"><strong>Kurz gesagt:</strong> %s</p>'
            '<h2>Typische Themen</h2><ul>%s</ul>'
            '<h2>Artikel</h2>%s'
            '<h2>Häufige Fragen</h2>%s'
            '<h2>Weitere Rubriken</h2><ul>%s</ul>'
            '<p><a href="/technik/%s/feed.xml">RSS-Feed dieser Rubrik</a> · <a href="/technik/">Alle Rubriken</a></p></main>'
            % (E(label), E(desc), E(desc),
               ''.join('<li>%s</li>' % E(t) for t in topics), article_list(arts), faq_html, others, slug))), faq


def press_hub_body():
    return (CSS + '<main class="w"><div class="hero"><h1>Presse</h1>'
            '<p>Logos, Boilerplate, Farben und Ansprechpartner für Intelligenz Welt und Intelligenz Technik.</p></div>'
            '<div class="it-grid">'
            '<section class="it-card"><h2><a href="/presse/intelligenz-welt/">Pressekit Intelligenz Welt</a></h2>'
            '<p>Deutschsprachiges KI-Magazin mit englischer Ausgabe: Modelle, Tools, Unternehmen und Einordnungen.</p></section>'
            '<section class="it-card"><h2><a href="/presse/intelligenz-technik/">Pressekit Intelligenz Technik</a></h2>'
            '<p>ComputerWissen-Sparte von Intelligenz Welt: Windows, Linux, Sicherheit, Smartphones und Heimnetz.</p></section>'
            '</div><p>Kontakt: <a href="/kontakt/">Kontaktseite</a> · <a href="/redaktion/">Redaktionelle Grundsätze</a></p></main>')


def press_iw_body(base):
    return (CSS + '<main class="w"><nav aria-label="Brotkrumen"><a href="/presse/">Presse</a> / Intelligenz Welt</nav>'
            '<div class="hero"><h1>Pressekit Intelligenz Welt</h1>'
            '<p>Intelligenz Welt ist ein deutschsprachiges KI-Magazin für aktuelle Modelle, Tools, Unternehmen und Einordnungen, ergänzt um eine englische Ausgabe.</p></div>'
            '<h2>Logo</h2><p><img class="it-logo" src="/assets/branding/logo.svg" alt="Logo von Intelligenz Welt" width="180" height="180"></p>'
            '<div class="it-dl"><a href="/assets/branding/logo.svg" download>Logo SVG</a>'
            '<a href="/assets/branding/logo-512.png" download>Logo PNG 512</a>'
            '<a href="/assets/branding/logo-192.png" download>Logo PNG 192</a>'
            '<a href="/presse/intelligenz-welt-pressekit.zip" download>Pressekit als ZIP</a></div>'
            '<h2>Boilerplate</h2><p>Intelligenz Welt berichtet auf Deutsch und Englisch über künstliche Intelligenz, neue Modelle, Tools und ihre Folgen für Arbeit und Alltag.</p>'
            '<p>Intelligenz Welt is an independent German AI magazine by Philipp Paulik, covering new models, AI tools, companies, research and practical applications, with sources, context and clearly labelled AI-generated images.</p>'
            '<h2>Themen</h2><ul><li>KI-Modelle und Modellporträts</li><li>KI-Tools und Produktivität</li>'
            '<li>Unternehmen und Forschung</li><li>Ratgeber und Einordnungen</li><li>Englische KI-Nachrichten unter <a href="/en/">/en/</a></li>'
            '<li>ComputerWissen in der Sparte <a href="/technik/">Intelligenz Technik</a></li></ul>'
            '<h2>Farben</h2><table class="it-colors">'
            '<tr><td><span class="it-sw" style="background:#3888D8"></span>IW-Blau</td><td>#3888D8</td></tr>'
            '<tr><td><span class="it-sw" style="background:#093A6A"></span>Tiefblau</td><td>#093A6A</td></tr></table>'
            '<h2>Herausgeber</h2><p>Philipp Paulik ist Media- und Webdesigner, AI Expert und Strategist sowie Buchautor. '
            'Er betreibt mehrere KI-Newssites und verantwortet Intelligenz Welt redaktionell. '
            '<a href="/redakteur/philipp-paulik/">Autorenprofil</a></p>'
            '<h2>Nutzung</h2><p>Logo nicht verzerren oder umfärben, Schutzraum einhalten. Screenshots und Zitate mit Quellenangabe Intelligenz Welt und Link auf intelligenz-welt.de. '
            'Keine erfundenen Reichweitenzahlen, Kennzahlen nur mit Quelle und Stand-Datum.</p>'
            '<p><a href="/presse/intelligenz-technik/">Pressekit Intelligenz Technik</a> · <a href="/kontakt/">Kontakt</a></p></main>')


def press_technik_body(base):
    return (CSS + '<main class="w"><nav aria-label="Brotkrumen"><a href="/presse/">Presse</a> / Intelligenz Technik</nav>'
            '<div class="hero it-hero"><img src="/assets/branding/technik/signet-color.svg" alt="Signet von Intelligenz Technik" width="150" height="150">'
            '<div><h1>Pressekit Intelligenz Technik</h1><p class="it-sub">ein Teil von Intelligenz Welt</p>'
            '<p>Intelligenz Technik ist die ComputerWissen-Sparte von Intelligenz Welt und erklärt Windows, Linux, Software, Sicherheit, Smartphones, Hardware und Heimnetz.</p></div></div>'
            '<h2>Logo und Signet</h2><p><img class="it-logo" src="/assets/branding/technik/lockup-horizontal-color.svg" alt="Logo Intelligenz Technik, ein Teil von Intelligenz Welt"></p>'
            '<div class="it-dark"><img src="/assets/branding/technik/lockup-horizontal-dark.svg" alt="Logo Intelligenz Technik auf dunklem Grund"></div>'
            '<div class="it-dl"><a href="/assets/branding/technik/signet-color.svg" download>Signet SVG</a>'
            '<a href="/assets/branding/technik/lockup-horizontal-color.svg" download>Lockup SVG</a>'
            '<a href="/assets/branding/technik/signet-color-512.png" download>Signet PNG 512</a>'
            '<a href="/assets/branding/technik/signet-mono-black.svg" download>Mono Schwarz</a>'
            '<a href="/assets/branding/technik/signet-mono-white.svg" download>Mono Weiß</a>'
            '<a href="/presse/intelligenz-technik-pressekit.zip" download>Pressekit als ZIP</a></div>'
            '<p>Das Signet ist ein isometrischer Würfel als Hardware, System und Baustein, oben als T geöffnet, rechts mit drei Chip-Schlitzen.</p>'
            '<h2>Boilerplate</h2><p>Intelligenz Technik, ein Teil von Intelligenz Welt, hilft Leserinnen und Lesern mit Windows, Linux, Handy, Sicherheit und Heimnetz, Schritt für Schritt und ohne Fachchinesisch.</p>'
            '<p>Intelligenz Technik is the computer-knowledge section of the AI magazine Intelligenz Welt, publishing eight German articles a day on operating systems, software, security, smartphones, hardware and home networks.</p>'
            '<h2>Rubriken</h2><ul>' + ''.join('<li><a href="/technik/%s/">%s</a>: %s</li>' % (slug, E(label), E(desc)) for _s, slug, label, desc, _t in RUBRICS) + '</ul>'
            '<h2>Farben und Schrift</h2><table class="it-colors">'
            '<tr><td><span class="it-sw" style="background:#093A6A"></span>Tiefblau</td><td>#093A6A</td></tr>'
            '<tr><td><span class="it-sw" style="background:#3888D8"></span>IW-Blau</td><td>#3888D8</td></tr>'
            '<tr><td><span class="it-sw" style="background:#BFE3F5"></span>Hellblau</td><td>#BFE3F5</td></tr>'
            '<tr><td><span class="it-sw" style="background:#0F2337"></span>Tintenblau</td><td>#0F2337</td></tr></table>'
            '<p>Wortmarke in Inter oder System Sans, fett. „Intelligenz“ in Tintenblau oder Weiß, „Technik“ in IW-Blau, Unterzeile immer „ein Teil von Intelligenz Welt“. Nie Grün, keine dekorativen Punkte, keine Eyebrows.</p>'
            '<h2>Herausgeber</h2><p>Philipp Paulik ist Media- und Webdesigner, AI Expert und Strategist sowie Buchautor und verantwortet Intelligenz Technik redaktionell. '
            '<a href="/redakteur/philipp-paulik/">Autorenprofil</a></p>'
            '<h2>Nutzung</h2><p>Logo nicht verzerren oder umfärben, Schutzraum einhalten, Unterzeile nicht entfernen. Zitate und Screenshots mit Quellenangabe Intelligenz Technik und Link auf die jeweilige Artikelseite.</p>'
            '<p><a href="/technik/">Zu Intelligenz Technik</a> · <a href="/presse/intelligenz-welt/">Pressekit Intelligenz Welt</a> · <a href="/kontakt/">Kontakt</a></p></main>')


def feed_xml(base, title, path, arts):
    items = ''.join(
        '<item><title>%s</title><link>%s%s</link><guid>%s%s</guid><description>%s</description>'
        '<pubDate>%s</pubDate><author>Philipp Paulik</author><category>%s</category></item>'
        % (E(a['title']), base, article_path(a), base, article_path(a), E(a['dek']),
           email.utils.format_datetime(a['_pub']), E(a['section'])) for a in arts[:60])
    return ('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>%s</title>'
            '<link>%s%s</link><description>ComputerWissen von Intelligenz Technik, ein Teil von Intelligenz Welt</description>'
            '<language>de</language>%s</channel></rss>' % (E(title), base, path, items))


def patch_sitemap(out, base, paths):
    sm = Path(out) / 'sitemap.xml'
    if not sm.exists():
        return
    x = sm.read_text(encoding='utf-8')
    add = ''
    for path in paths:
        url = base + path
        if '<loc>%s</loc>' % url in x:
            continue
        add += '<url><loc>%s</loc></url>' % url
    if add:
        sm.write_text(x.replace('</urlset>', add + '</urlset>'), encoding='utf-8')


def patch_llms(out, base):
    p = Path(out) / 'llms.txt'
    if not p.exists():
        return
    t = p.read_text(encoding='utf-8')
    if '/technik/' in t:
        return
    block = ('\n## Intelligenz Technik\n\n'
             '- [Intelligenz Technik](%s/technik/): ComputerWissen-Sparte von Intelligenz Welt\n' % base +
             ''.join('- [%s](%s/technik/%s/): %s\n' % (label, base, slug, desc) for _s, slug, label, desc, _t in RUBRICS) +
             '- [Presse](%s/presse/): Pressekits von Intelligenz Welt und Intelligenz Technik\n' % base)
    p.write_text(t.rstrip() + '\n' + block, encoding='utf-8')


def write_press_zips(out):
    presse = Path(out) / 'presse'
    presse.mkdir(parents=True, exist_ok=True)
    technik_src = ROOT / 'content' / 'branding' / 'technik'
    with zipfile.ZipFile(presse / 'intelligenz-technik-pressekit.zip', 'w', zipfile.ZIP_DEFLATED) as z:
        if technik_src.is_dir():
            for f in sorted(technik_src.iterdir()):
                if f.is_file():
                    z.write(f, 'intelligenz-technik/' + f.name)
        z.writestr('intelligenz-technik/boilerplate.txt',
                   'Intelligenz Technik, ein Teil von Intelligenz Welt, hilft Leserinnen und Lesern mit Windows, Linux, '
                   'Handy, Sicherheit und Heimnetz, Schritt für Schritt und ohne Fachchinesisch.\n'
                   'Herausgeber: Philipp Paulik. Kontakt über https://intelligenz-welt.de/kontakt/\n')
    iw_src = ROOT / 'content' / 'branding'
    with zipfile.ZipFile(presse / 'intelligenz-welt-pressekit.zip', 'w', zipfile.ZIP_DEFLATED) as z:
        if iw_src.is_dir():
            for f in sorted(iw_src.iterdir()):
                if f.is_file():
                    z.write(f, 'intelligenz-welt/' + f.name)
        z.writestr('intelligenz-welt/boilerplate.txt',
                   'Intelligenz Welt berichtet auf Deutsch und Englisch über künstliche Intelligenz, neue Modelle, '
                   'Tools und ihre Folgen für Arbeit und Alltag.\nHerausgeber: Philipp Paulik. '
                   'Kontakt über https://intelligenz-welt.de/kontakt/\n')


def copy_branding(out):
    src = ROOT / 'content' / 'branding' / 'technik'
    if src.is_dir():
        dst = Path(out) / 'assets' / 'branding' / 'technik'
        dst.mkdir(parents=True, exist_ok=True)
        for f in src.iterdir():
            if f.is_file():
                shutil.copy(f, dst / f.name)


def emit(page, out, base, root=None):
    arts = load_tech_articles(root or ROOT)
    copy_branding(out)
    paths = ['/technik/', '/presse/', '/presse/intelligenz-welt/', '/presse/intelligenz-technik/']
    hub_ld = [{'@context': 'https://schema.org', **tech_org(base)},
              {'@context': 'https://schema.org', '@type': 'CollectionPage', '@id': base + '/technik/',
               'name': 'Intelligenz Technik', 'url': base + '/technik/', 'inLanguage': 'de-DE',
               'publisher': {'@id': base + '/technik/#org'},
               'mainEntity': {'@type': 'ItemList', 'itemListElement': [
                   {'@type': 'ListItem', 'position': i + 1, 'url': base + article_path(a), 'name': a['title']}
                   for i, a in enumerate(arts[:20])]}},
              {'@context': 'https://schema.org', **breadcrumb(base, [('/technik/', 'Intelligenz Technik')])}]
    page('/technik/', 'Intelligenz Technik: ComputerWissen zu Windows, Handy und Heimnetz',
         'Intelligenz Technik, ein Teil von Intelligenz Welt: Anleitungen, Warnungen und Kaufberatungen zu Windows, Linux, Software, Sicherheit, Smartphones, Hardware und Heimnetz.',
         hub_body(arts), hub_ld, act='/technik/')
    for section, slug, label, desc, topics in RUBRICS:
        path = '/technik/%s/' % slug
        paths.append(path)
        rubric_arts = [a for a in arts if a['section'] == section]
        body, faq = rubric_body(section, slug, label, desc, topics, rubric_arts)
        ld = [{'@context': 'https://schema.org', '@type': 'CollectionPage', '@id': base + path,
               'name': '%s | Intelligenz Technik' % label, 'url': base + path, 'inLanguage': 'de-DE',
               'publisher': {'@id': base + '/technik/#org'},
               'mainEntity': {'@type': 'ItemList', 'itemListElement': [
                   {'@type': 'ListItem', 'position': i + 1, 'url': base + article_path(a), 'name': a['title']}
                   for i, a in enumerate(rubric_arts[:20])]}},
              {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
                  {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]},
              {'@context': 'https://schema.org', **breadcrumb(base, [('/technik/', 'Intelligenz Technik'), (path, label)])}]
        page(path, '%s: Anleitungen und Tipps | Intelligenz Technik' % label, desc, body, ld, act='/technik/')
        feed_dir = Path(out) / 'technik' / slug
        feed_dir.mkdir(parents=True, exist_ok=True)
        (feed_dir / 'feed.xml').write_text(feed_xml(base, 'Intelligenz Technik: %s' % label, path, rubric_arts), encoding='utf-8')
    (Path(out) / 'technik').mkdir(parents=True, exist_ok=True)
    (Path(out) / 'technik' / 'feed.xml').write_text(feed_xml(base, 'Intelligenz Technik', '/technik/', arts), encoding='utf-8')
    page('/presse/', 'Presse: Pressekits von Intelligenz Welt und Intelligenz Technik',
         'Logos, Boilerplate, Farben und Ansprechpartner für Intelligenz Welt und Intelligenz Technik.',
         press_hub_body(),
         [{'@context': 'https://schema.org', '@type': 'AboutPage', '@id': base + '/presse/', 'name': 'Presse', 'url': base + '/presse/'},
          {'@context': 'https://schema.org', **breadcrumb(base, [('/presse/', 'Presse')])}], act='/presse/')
    page('/presse/intelligenz-welt/', 'Pressekit Intelligenz Welt: Logo, Boilerplate und Farben',
         'Pressekit von Intelligenz Welt: Logo als SVG und PNG, Boilerplate auf Deutsch und Englisch, Farben, Herausgeber und Nutzungsregeln.',
         press_iw_body(base),
         [{'@context': 'https://schema.org', '@type': 'AboutPage', '@id': base + '/presse/intelligenz-welt/',
           'name': 'Pressekit Intelligenz Welt', 'url': base + '/presse/intelligenz-welt/'},
          {'@context': 'https://schema.org', **breadcrumb(base, [('/presse/', 'Presse'), ('/presse/intelligenz-welt/', 'Intelligenz Welt')])}],
         act='/presse/')
    page('/presse/intelligenz-technik/', 'Pressekit Intelligenz Technik: Logo, Boilerplate und Farben',
         'Pressekit von Intelligenz Technik, ein Teil von Intelligenz Welt: Würfel-Chip-Signet, Lockups, Boilerplate, Rubriken, Farben und Nutzungsregeln.',
         press_technik_body(base),
         [{'@context': 'https://schema.org', **tech_org(base)},
          {'@context': 'https://schema.org', '@type': 'AboutPage', '@id': base + '/presse/intelligenz-technik/',
           'name': 'Pressekit Intelligenz Technik', 'url': base + '/presse/intelligenz-technik/'},
          {'@context': 'https://schema.org', **breadcrumb(base, [('/presse/', 'Presse'), ('/presse/intelligenz-technik/', 'Intelligenz Technik')])}],
         act='/presse/')
    write_press_zips(out)
    patch_sitemap(out, base, paths)
    patch_llms(out, base)
    print('iw_technik: %d pages, %d technik articles' % (len(paths), len(arts)))
    return paths
