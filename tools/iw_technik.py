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
       '.it-toc{background:#f2f8fe;border:1px solid rgba(15,35,55,.08);border-radius:16px;padding:18px 22px;margin:20px 0}'
       '.it-toc ol{margin:8px 0 0;padding-left:22px;line-height:1.9}'
       '.it-fig{margin:22px 0}.it-fig img{width:100%;height:auto;border-radius:16px;display:block}'
       '.it-fig figcaption{color:var(--mut);font-size:13px;margin-top:8px}'
       '.it-callout{background:#eef6fd;border-radius:14px;padding:16px 20px;margin:18px 0}'
       '.it-take{background:#093A6A;color:#fff;border-radius:16px;padding:20px 24px;margin:20px 0}'
       '.it-take ul{margin:8px 0 0;padding-left:20px;line-height:1.8}'
       'table.it-tab{border-collapse:collapse;width:100%;margin:16px 0}table.it-tab th,table.it-tab td{border:1px solid rgba(15,35,55,.1);padding:9px 12px;text-align:left;vertical-align:top}'
       'table.it-tab th{background:#eef6fd}'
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


def hub_body(arts, pillars=()):
    latest = article_list(arts[:12])
    return (CSS + '<main class="w"><div class="hero">'
            '<h1>ComputerWissen ohne Fachchinesisch</h1>'
            '<p>Windows, Linux, Software, Sicherheit, Smartphones, Hardware und Heimnetz. '
            'Anleitungen, Warnungen und Kaufberatungen mit Quellen und klaren Schritten, acht neue Artikel am Tag.</p></div>'
            '<p class="it-answer"><strong>Kurz gesagt:</strong> Intelligenz Technik beantwortet die Fragen, die am PC, Handy und Router wirklich auftauchen, '
            'und verlinkt bei KI-Themen zurück auf <a href="/">Intelligenz Welt</a>.</p>'
            + rubric_cards() +
            ('<h2>Ratgeber</h2>' + pillar_cards(list(pillars)) if pillars else '') +
            '<h2>Neueste Artikel</h2>' + latest +
            '<p><a href="/technik/feed.xml">RSS-Feed von Intelligenz Technik</a> · <a href="/presse/intelligenz-technik/">Pressekit</a> · '
            '<a href="/redaktion/">Redaktionelle Grundsätze</a></p></main>')


def rubric_body(section, slug, label, desc, topics, arts, pillars=()):
    faq = [
        ('Was finde ich in der Rubrik %s?' % label, desc),
        ('Wie oft erscheinen neue Artikel?', 'Intelligenz Technik veröffentlicht täglich acht Beiträge über alle fünf Rubriken. Jede Rubrik bekommt regelmäßig neue Anleitungen, Warnungen oder Kaufberatungen.'),
        ('Sind die Anleitungen geprüft?', 'Jeder Artikel nennt seine Quellen, Voraussetzungen und Risiken. Warnungen erscheinen nur mit belegter Grundlage und konkreten Schutzschritten.'),
    ]
    faq_html = ''.join('<h3>%s</h3><p>%s</p>' % (E(q), E(a)) for q, a in faq)
    others = ''.join('<li><a href="/technik/%s/">%s</a></li>' % (s, E(l)) for _sec, s, l, _d, _t in RUBRICS if s != slug)
    pcards = pillar_cards(list(pillars), slug)
    pillar_html = '<h2>Ratgeber</h2>' + pcards if pcards else ''
    body = (CSS + '<main class="w"><nav aria-label="Brotkrumen"><a href="/technik/">Intelligenz Technik</a> / '
            + E(label) + '</nav>'
            + '<div class="hero"><h1>' + E(label) + '</h1><p>' + E(desc) + '</p></div>'
            + '<p class="it-answer"><strong>Kurz gesagt:</strong> ' + E(desc) + '</p>'
            + '<h2>Typische Themen</h2><ul>' + ''.join('<li>%s</li>' % E(t) for t in topics) + '</ul>'
            + pillar_html
            + '<h2>Artikel</h2>' + article_list(arts)
            + '<h2>Häufige Fragen</h2>' + faq_html
            + '<h2>Weitere Rubriken</h2><ul>' + others + '</ul>'
            + '<p><a href="/technik/' + slug + '/feed.xml">RSS-Feed dieser Rubrik</a> · '
              '<a href="/technik/">Alle Rubriken</a></p></main>')
    return body, faq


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


def load_pillars(root):
    d = Path(root) / 'content' / 'technik-pillars'
    out = []
    if d.is_dir():
        for f in sorted(d.glob('*.json')):
            try:
                out.append(json.loads(f.read_text(encoding='utf-8')))
            except Exception as e:
                print('iw_technik: pillar %s skipped: %s' % (f.name, e))
    return out


def pillar_cards(pillars, rubric_slug=None):
    sel = [x for x in pillars if rubric_slug is None or x.get('rubric_slug') == rubric_slug]
    if not sel:
        return ''
    cards = ''.join(
        '<a class="it-acard" href="/technik/%s/"><img src="/assets/editorial/pillars/%s" width="800" height="450" alt="%s" loading="lazy" decoding="async">'
        '<div class="cb"><span class="it-tag">Ratgeber</span><h3>%s</h3><p>%s</p></div></a>'
        % (x['slug'], E(x['sections'][0]['image']['file'].replace('.jpg', '-800.jpg')),
           E(x['sections'][0]['image']['alt']), E(x['title']), E(x['dek'])) for x in sel)
    return '<div class="it-cards">%s</div>' % cards


def render_blocks(blocks):
    html = ''
    for b in blocks:
        t = b.get('type')
        if t == 'p':
            html += '<p>%s</p>' % E(b['text'])
        elif t in ('ul', 'ol'):
            html += '<%s>%s</%s>' % (t, ''.join('<li>%s</li>' % E(i) for i in b['items']), t)
        elif t == 'table':
            html += ('<table class="it-tab"><tr>%s</tr>%s</table>'
                     % (''.join('<th>%s</th>' % E(h) for h in b['headers']),
                        ''.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % E(c) for c in row) for row in b['rows'])))
        elif t == 'callout':
            html += '<div class="it-callout"><strong>%s</strong><p>%s</p></div>' % (E(b.get('title', 'Wichtig')), E(b['text']))
    return html


def pillar_body(x, arts_by_slug, pillars):
    toc = ''.join('<li><a href="#%s">%s</a></li>' % (E(sec['id']), E(sec['heading'])) for sec in x['sections'])
    secs = ''
    for i, sec in enumerate(x['sections']):
        img = sec['image']
        loading = 'eager' if i == 0 else 'lazy'
        secs += ('<section id="%s"><h2>%s</h2>'
                 '<figure class="it-fig"><img src="/assets/editorial/pillars/%s" srcset="/assets/editorial/pillars/%s 800w, /assets/editorial/pillars/%s 1600w" '
                 'sizes="(max-width:800px) 100vw, 900px" width="1600" height="900" alt="%s" loading="%s" decoding="async">'
                 '<figcaption>%s · Intelligenz Technik (KI-generiert)</figcaption></figure>%s</section>'
                 % (E(sec['id']), E(sec['heading']), E(img['file']), E(img['file'].replace('.jpg', '-800.jpg')),
                    E(img['file']), E(img['alt']), loading, E(img['caption']), render_blocks(sec['blocks'])))
    faq_html = ''.join('<h3>%s</h3><p>%s</p>' % (E(q['question']), E(q['answer'])) for q in x['faq'])
    rel = [arts_by_slug[s] for s in x.get('related_articles', []) if s in arts_by_slug]
    others = [o for o in pillars if o['slug'] != x['slug']]
    sources = ''.join('<li><a href="%s" rel="noopener">%s</a> (abgerufen %s)</li>'
                      % (E(s['url']), E(s['title']), E(s.get('accessed', ''))) for s in x['sources'])
    return (CSS + '<main class="w"><nav aria-label="Brotkrumen"><a href="/technik/">Intelligenz Technik</a> / '
            '<a href="/technik/%s/">%s</a> / Ratgeber</nav>' % (E(x['rubric_slug']), E(RUBRIC_LABEL.get(x['section'], 'Ratgeber')))
            + '<div class="hero"><h1>%s</h1><p>%s</p></div>'
            '<p class="it-answer"><strong>Kurz gesagt:</strong> %s</p>'
            '<div class="it-take"><strong>Das Wichtigste</strong><ul>%s</ul></div>'
            '<nav class="it-toc" aria-label="Inhaltsverzeichnis"><strong>Inhalt</strong><ol>%s</ol></nav>'
            '%s'
            '<h2>Häufige Fragen</h2>%s'
            % (E(x['title']), E(x['dek']), E(x['short_answer']),
               ''.join('<li>%s</li>' % E(t) for t in x['key_takeaways']), toc, secs, faq_html)
            + ('<h2>Passende Artikel</h2>' + article_list(rel) if rel else '')
            + '<h2>Weitere Ratgeber</h2>' + pillar_cards(others)
            + '<h2>Quellen</h2><ul>%s</ul>' % sources
            + '<p class="it-meta">Redaktion Intelligenz Technik, ein Teil von <a href="/">Intelligenz Welt</a> · '
              '<a href="/technik/feed.xml">RSS-Feed</a> · <a href="/redaktion/">Redaktionelle Grundsätze</a></p></main>')


def copy_pillar_images(out, root):
    src = Path(root) / 'content' / 'images' / 'pillars'
    if src.is_dir():
        dst = Path(out) / 'assets' / 'editorial' / 'pillars'
        dst.mkdir(parents=True, exist_ok=True)
        for f in src.iterdir():
            if f.is_file():
                shutil.copy(f, dst / f.name)


def patch_sitemap_pillars(out, base, pillars):
    sm = Path(out) / 'sitemap.xml'
    if not sm.exists():
        return
    x = sm.read_text(encoding='utf-8')
    if 'xmlns:image' not in x:
        x = x.replace('<urlset ', '<urlset xmlns:image="http://www.google.com/schemas/sitemap-image/1.1" ', 1)
    add = ''
    for pil in pillars:
        url = '%s/technik/%s/' % (base, pil['slug'])
        if '<loc>%s</loc>' % url in x:
            continue
        imgs = ''.join('<image:image><image:loc>%s/assets/editorial/pillars/%s</image:loc>'
                       '<image:title>%s</image:title><image:caption>%s</image:caption></image:image>'
                       % (base, E(sec['image']['file']), E(sec['image']['alt']), E(sec['image']['caption']))
                       for sec in pil['sections'])
        add += '<url><loc>%s</loc>%s</url>' % (url, imgs)
    if add:
        sm.write_text(x.replace('</urlset>', add + '</urlset>'), encoding='utf-8')
    elif 'xmlns:image' in x:
        sm.write_text(x, encoding='utf-8')


CHROME_CSS = """<style>
.it-head{background:rgba(255,255,255,.96);border-bottom:1px solid rgba(15,35,55,.08);position:sticky;top:0;z-index:20;backdrop-filter:blur(8px)}
.it-head .top{display:flex;align-items:center;gap:16px;padding:14px 0 0}
.it-brand{display:flex;align-items:center;gap:14px;text-decoration:none;color:#0f2337}
.it-brand img{width:58px;height:58px}
.it-word{font-size:31px;font-weight:850;letter-spacing:-.03em;line-height:1}
.it-word b{color:#3888d8}
.it-from{font-size:13px;color:#5b7186;margin-top:3px}
.it-head .sp{flex:1}
.it-search{display:flex;align-items:center;gap:8px;border:1px solid rgba(15,35,55,.1);border-radius:999px;padding:8px 8px 8px 16px}
.it-search input{border:0;outline:0;font:inherit;font-size:14px;min-width:210px;background:none;color:#0f2337}
.it-search button{border:0;background:#093a6a;color:#fff;border-radius:999px;padding:7px 14px;font:inherit;font-size:14px;font-weight:650;cursor:pointer}
.it-iwlink{font-size:14px;font-weight:700;color:#093a6a;text-decoration:none;white-space:nowrap}
.it-mainnav{display:flex;gap:4px;margin-top:12px;flex-wrap:wrap}
.it-mainnav a{padding:9px 14px;font-size:15px;font-weight:600;color:#0f2337;text-decoration:none;border-radius:10px 10px 0 0}
.it-mainnav a.on{background:#093a6a;color:#fff}
.it-mainnav a:hover{background:#eef6fd}.it-mainnav a.on:hover{background:#093a6a}
.it-foot{background:#0f2337;color:#b9cbdd;margin-top:80px;padding:44px 0 28px;font-size:14px}
.it-foot a{color:#cbd5e1;text-decoration:none}.it-foot a:hover{color:#fff}
.it-foot .cols{display:grid;grid-template-columns:1.6fr 1fr 1fr 1fr;gap:40px}
.it-foot .brand{display:flex;align-items:center;gap:14px}
.it-foot .brand img{width:52px;height:52px}
.it-foot .word{font-size:26px;font-weight:850;letter-spacing:-.03em;color:#fff;line-height:1}
.it-foot .word b{color:#3888d8}
.it-foot .from{font-size:13px;color:#8fb6d9;margin-top:3px}
.it-foot h4{color:#fff;margin:4px 0 12px;font-size:15px}
.it-foot .cols a{display:block;margin:7px 0}
.it-foot .base{border-top:1px solid rgba(255,255,255,.09);margin-top:30px;padding-top:16px;font-size:13px;display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}
.it-foot .iw-consent-open{background:none;border:0;padding:0;margin:7px 0;font:inherit;color:#cbd5e1;cursor:pointer;text-align:left;display:block}
@media(max-width:900px){.it-foot .cols{grid-template-columns:1fr 1fr}.it-search{display:none}.it-word{font-size:24px}.it-brand img{width:46px;height:46px}}
@media(max-width:560px){.it-foot .cols{grid-template-columns:1fr}.it-iwlink{display:none}}
</style>"""


def technik_header(current='/technik/'):
    items = [('/technik/', 'Übersicht')] + [('/technik/%s/' % slug, label) for _s, slug, label, _d, _t in RUBRICS]
    nav = ''.join('<a href="%s"%s>%s</a>' % (h, ' class="on" aria-current="page"' if current == h else '', E(t))
                  for h, t in items)
    return (CHROME_CSS + '<header class="it-head"><div class="w"><div class="top">'
            '<a class="it-brand" href="/technik/" aria-label="Intelligenz Technik, von Intelligenz Welt">'
            '<img src="/assets/branding/technik/signet-color.svg" alt="" width="58" height="58">'
            '<span><span class="it-word">Intelligenz <b>Technik</b></span>'
            '<span class="it-from" style="display:block">von Intelligenz Welt</span></span></a>'
            '<span class="sp"></span>'
            '<form class="it-search" action="/suche/" method="get" role="search">'
            '<label class="sr" for="it-q">Intelligenz Technik durchsuchen</label>'
            '<input id="it-q" name="q" type="search" placeholder="Suche: FRITZ!Box, Windows, WhatsApp …">'
            '<button type="submit">Suchen</button></form>'
            '<a class="it-iwlink" href="/">Zu Intelligenz Welt →</a></div>'
            '<nav class="it-mainnav" aria-label="Rubriken von Intelligenz Technik">' + nav + '</nav>'
            '</div></header>')


def technik_footer(pillars=()):
    import datetime
    year = datetime.datetime.now().year
    rubrics = ''.join('<a href="/technik/%s/">%s</a>' % (slug, E(label)) for _s, slug, label, _d, _t in RUBRICS)
    guides = ''.join('<a href="/technik/%s/">%s</a>' % (x['slug'], E(x['title'].split(':')[0])) for x in pillars[:6])
    return ('<footer class="it-foot"><div class="w"><div class="cols"><div>'
            '<a class="brand" href="/technik/" aria-label="Intelligenz Technik, von Intelligenz Welt">'
            '<img src="/assets/branding/technik/signet-color.svg" alt="" width="52" height="52">'
            '<span><span class="word">Intelligenz <b>Technik</b></span>'
            '<span class="from" style="display:block">von Intelligenz Welt</span></span></a>'
            '<p style="line-height:1.6;max-width:340px">ComputerWissen-Sparte von Intelligenz Welt. '
            'Acht deutsche Artikel am Tag zu Windows, Linux, Handy, Sicherheit und Heimnetz.</p></div>'
            '<div><h4>Rubriken</h4>' + rubrics + '</div>'
            '<div><h4>Ratgeber</h4>' + guides + '</div>'
            '<div><h4>Mehr</h4><a href="/">Intelligenz Welt</a><a href="/technik/feed.xml">RSS-Feed</a>'
            '<a href="/presse/intelligenz-technik/">Pressekit</a><a href="/redaktion/">Redaktion</a>'
            '<a href="/kontakt/">Kontakt</a><a href="/impressum/">Impressum</a><a href="/datenschutz/">Datenschutz</a>'
            '<button type="button" class="iw-consent-open" data-iw-consent-open>Datenschutzeinstellungen</button>'
            '<span id="iw-consent-status" class="sr" role="status"></span></div>'
            '</div><div class="base"><span>© %d Intelligenz Technik · von Intelligenz Welt</span>'
            '<span>Herausgeber: <a href="/redakteur/philipp-paulik/" rel="author">Philipp Paulik</a></span></div>'
            '</div></footer>' % year)


def apply_chrome(out, pillars):
    """Eigener Header/Footer nur auf /technik/-Seiten, Rest der Site bleibt Intelligenz Welt."""
    base_dir = Path(out) / 'technik'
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
        current = '/technik/'
        for _s, slug, _l, _d, _t in RUBRICS:
            if rel.startswith('/technik/%s/' % slug):
                current = '/technik/%s/' % slug
        t = t[:i] + technik_header(current) + t[j + len('</header>'):]
        k = t.rfind('<footer')
        m = t.find('</footer>', k)
        if k >= 0 and m >= 0:
            t = t[:k] + technik_footer(pillars) + t[m + len('</footer>'):]
        t = t.replace('<meta property="og:site_name" content="Intelligenz Welt">',
                      '<meta property="og:site_name" content="Intelligenz Technik">', 1)
        t = t.replace('<link rel="alternate" type="application/rss+xml" title="Intelligenz Welt" href="/feed.xml">',
                      '<link rel="alternate" type="application/rss+xml" title="Intelligenz Technik" href="/technik/feed.xml">', 1)
        f.write_text(t, encoding='utf-8')
        n += 1
    return n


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
    pillars = load_pillars(root or ROOT)
    copy_branding(out)
    copy_pillar_images(out, root or ROOT)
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
         hub_body(arts, pillars), hub_ld, act='/technik/')
    for section, slug, label, desc, topics in RUBRICS:
        path = '/technik/%s/' % slug
        paths.append(path)
        rubric_arts = [a for a in arts if a['section'] == section]
        body, faq = rubric_body(section, slug, label, desc, topics, rubric_arts, pillars)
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
    arts_by_slug = {a['slug']: a for a in arts}
    for pil in pillars:
        path = '/technik/%s/' % pil['slug']
        ld = [{'@context': 'https://schema.org', '@type': 'Article', '@id': base + path,
               'headline': pil['title'], 'description': pil['dek'], 'inLanguage': 'de-DE',
               'url': base + path, 'publisher': {'@id': base + '/technik/#org'},
               'author': {'@type': 'Person', '@id': 'https://philipp-paulik.de/#person', 'name': 'Philipp Paulik'},
               'image': [{'@type': 'ImageObject', 'url': '%s/assets/editorial/pillars/%s' % (base, sec['image']['file']),
                          'width': 1600, 'height': 900, 'caption': sec['image']['caption']} for sec in pil['sections']],
               'citation': [s['url'] for s in pil['sources']]},
              {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
                  {'@type': 'Question', 'name': q['question'],
                   'acceptedAnswer': {'@type': 'Answer', 'text': q['answer']}} for q in pil['faq']]},
              {'@context': 'https://schema.org', **breadcrumb(base, [('/technik/', 'Intelligenz Technik'),
                  ('/technik/%s/' % pil['rubric_slug'], RUBRIC_LABEL.get(pil['section'], 'Rubrik')),
                  (path, pil['title'])])}]
        page(path, '%s | Intelligenz Technik' % pil['title'], pil['dek'],
             pillar_body(pil, arts_by_slug, pillars), ld, act='/technik/')
    write_press_zips(out)
    patch_sitemap(out, base, paths)
    patch_sitemap_pillars(out, base, pillars)
    chrome_pages = apply_chrome(out, pillars)
    print('iw_technik: chrome on %d technik pages' % chrome_pages)
    patch_llms(out, base)
    print('iw_technik: %d pages, %d technik articles, %d pillars' % (len(paths) + len(pillars), len(arts), len(pillars)))
    return paths
