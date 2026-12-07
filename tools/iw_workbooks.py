"""Public previews + opt-in client; no PDFs, secrets or reader data in static site."""
import html,json,re,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'content/iw-workbooks'
e=lambda s:html.escape(str(s),quote=True)
API='https://daily-hob-newsletter.vercel.app/lw/api/iw-workbook'
LIVE=(os.environ.get('IW_WORKBOOK_ENABLE_UI') or '1')=='1'
def catalog():
    p=DATA/'catalog.json'
    return json.loads(p.read_text(encoding='utf-8')) if p.is_file() else []
def signup(slug,kind='PDF'):
    if not LIVE:
        return '<p class="iw-wb-status"><strong>Vorschau</strong> · Der geschützte PDF-Zugang folgt.</p>'
    return f'''<div class="iw-wb-sign" data-wb-slug="{e(slug)}" data-wb-kind="{e(kind)}">
<p class="iw-wb-status" role="status">Die Verfügbarkeit wird geprüft.</p>
<form hidden aria-label="PDF-Zugang anfordern" method="post">
<label>E-Mail-Adresse<input type="email" name="email" autocomplete="email" maxlength="254" required></label>
<div class="iw-wb-hp" aria-hidden="true"><label>Leer lassen<input name="website" tabindex="-1" autocomplete="off"></label></div>
<label class="iw-wb-consent"><input type="checkbox" name="consent" required> Ich möchte einen einmaligen Bestätigungslink für diesen PDF-Zugang erhalten. Kein Newsletter.</label>
<button type="submit">Bestätigungslink anfordern</button>
<small><a href="/datenschutz/#workbooks-und-archiv-pdf-zugang">Datenschutz zum PDF-Zugang</a></small>
</form><noscript>Für die E-Mail-Bestätigung und den geschützten Download muss JavaScript aktiv sein.</noscript></div>'''
def card(platform, expected_group='ki-plattformen'):
    item=next((x for x in catalog() if x['platform']==platform and x.get('group','ki-plattformen')==expected_group),None)
    if not item:return '',None
    d=item
    group=d.get('group','ki-plattformen')
    is_analysis=group=='ki-benchmarks'
    kind={'ki-benchmarks':'KI-Analyse','ki-modelle':'Modell-Dossier','unternehmen':'Unternehmensdossier'}.get(group,'Workbook')
    page_url='https://intelligenz-welt.de/'+group+'/'+platform+'/'
    body=f'''<section id="workbook" class="iw-wb" data-wb-api="{API}">
<img class="iw-wb-cover" src="/assets/workbooks/{e(d['slug'])}.webp" width="424" height="600" alt="Cover: {e(d['title'])}" loading="lazy" decoding="async">
<div class="iw-wb-text"><h2>{e(d['title'])}</h2><p>{e(d['deck'])}</p><p><strong>{'Was du prüfen kannst:' if group!='ki-plattformen' else 'Dein Ergebnis:'}</strong> {e(d['goal'])}</p>
<details><summary>Kapitel und Übungen</summary><ol>{''.join('<li>'+e(x)+'</li>' for x in d['chapters'])}</ol></details>
<p>{kind} · Gratis als PDF · {int(d['pages'])} Seiten · Ausgabe {e(d['issue'])}</p>{signup(d['slug'],kind)}<p><a href="/archiv/">Alle Ausgaben und Workbooks</a></p></div></section>
<link rel="stylesheet" href="/assets/workbooks/workbooks.css?v=archive-20261207-v1"><script defer src="/assets/workbooks/workbooks.js?v=archive-20261207-v1"></script>'''
    entity={'@type':'CreativeWork','@id':page_url+'#workbook',
            'name':d['title'],'description':d['deck'],'image':'https://intelligenz-welt.de/assets/workbooks/'+d['slug']+'.webp',
            'isAccessibleForFree':True,'inLanguage':'de','datePublished':'2026-12-07',
            'publisher':{'@type':'Organization','name':'Intelligenz Welt','url':'https://intelligenz-welt.de/'},
            'about':{'@id':page_url+'#entity'}}
    return body,entity
def archive_markup():
    return '''<section class="iw-wb-archive" id="iw-wb-library" hidden>
<h2>Ausgaben und Workbooks durchsuchen</h2><div class="iw-wb-filters">
<label>Suchbegriff<input id="iw-wb-search" type="search" placeholder="z. B. Runway oder 06.12.2026"></label>
<label>Format<select id="iw-wb-kind"><option value="">Alle Formate</option><option value="daily">Tagesausgaben</option><option value="workbook">Workbooks</option><option value="analysis">KI-Analysen</option><option value="model">Modell-Dossiers</option><option value="company">Unternehmensdossiers</option></select></label>
<label>Monat<select id="iw-wb-month"><option value="">Alle Monate</option></select></label></div>
<p id="iw-wb-count" aria-live="polite"></p><ul id="iw-wb-results" class="iw-wb-results"></ul></section>'''
def emit(page,out):
    if not catalog():return
    out=Path(out)
    web=out/'assets/workbooks';web.mkdir(parents=True,exist_ok=True)
    for p in (DATA/'public').iterdir():
        if p.suffix not in ('.webp','.css','.js'):raise ValueError('Non-public format in workbook asset directory')
        (web/p.name).write_bytes(p.read_bytes())
    data=json.dumps({'workbooks':catalog()},ensure_ascii=False).replace('<','\\u003c')
    (web/'catalog.json').write_text(data,encoding='utf-8')
    attrs=f'data-wb-api="{API}"'
    suffix='<link rel="stylesheet" href="/assets/workbooks/workbooks.css?v=archive-20261207-v1"><script defer src="/assets/workbooks/workbooks.js?v=archive-20261207-v1"></script>'
    page('/archiv/','Archiv: Tagesausgaben und Digital Goods | Intelligenz Welt','Frühere KI-Tagesausgaben, Plattform-Workbooks und KI-Analysen von Intelligenz Welt. Nach Stichwort, Format und Monat filtern.',
        f'<main class="w iw-wb-page" {attrs}><h1>Archiv</h1><p>Frühere KI-Tagesausgaben und 40 Workbooks, Analysen und Dossiers. Nutze deinen bestätigten Zugang oder öffne das Archiv per einmaligem E-Mail-Link. Dafür wird kein Newsletter abonniert.</p><div id="iw-wb-entry">{signup("archive")}</div><p><a href="/berichte/">Zur aktuellen Tagesausgabe</a></p>{archive_markup()}</main>{suffix}',
        {'@context':'https://schema.org','@type':'CollectionPage','name':'Archiv von Intelligenz Welt','url':'https://intelligenz-welt.de/archiv/','inLanguage':'de','isAccessibleForFree':True})
    page('/workbook-bestaetigen/','PDF-Zugang bestätigen | Intelligenz Welt','E-Mail-Bestätigung für den PDF-Zugang zu Intelligenz Welt.',
        f'<main class="w iw-wb-page" {attrs}><h1>PDF-Zugang bestätigen</h1><p id="iw-wb-confirm-status" role="status">Bestätigungslink wird geprüft.</p><button id="iw-wb-confirm" hidden>E-Mail bestätigen</button><button id="iw-wb-save" hidden>PDF herunterladen</button><p><a href="/archiv/">Zum Archiv</a></p>{archive_markup()}</main>{suffix}')
    report=out/'berichte/index.html'
    if report.is_file():
        s=report.read_text()
        anchor='<section class="rl-section" id="archiv">'
        link='<p class="rl-fine"><a href="/archiv/">Archiv durchsuchen und Workbooks finden</a></p>'
        if anchor in s and link not in s: report.write_text(s.replace(anchor,anchor+link,1))
    privacy=out/'datenschutz/index.html'
    if LIVE and privacy.is_file():
        s=privacy.read_text(encoding='utf-8')
        marker='<h2 id="workbooks-und-archiv-pdf-zugang">'
        if marker not in s:
            detail=(marker+'Workbooks und Archiv: PDF-Zugang</h2>'
                    '<p>Wenn du einen Zugangslink anforderst, verarbeiten wir deine E-Mail-Adresse, um sie zu bestätigen und dir Zugang zum gewünschten PDF oder zum Archiv zu geben. '
                    'Rechtsgrundlage ist deine Einwilligung nach Art. 6 Abs. 1 lit. a DSGVO. Der Link ist einmalig nutzbar und läuft nach 20 Minuten ab. '
                    'Ein bestätigter Zugang zur IW-Tagesausgabe wird wiederverwendet; dafür entsteht kein zweiter Eintrag. Neue Archiv-Zugänge werden getrennt mit E-Mail-Adresse, Bestätigungszeitpunkt und Textversion gespeichert. '
                    'Daraus entsteht kein Newsletter-Abonnement.</p>'
                    '<p>Wir verwenden Vercel (Hosting und geschützter Speicher) und Resend (Versand des Bestätigungslinks). '
                    'Technische Anfragedaten dienen unter anderem der Missbrauchsbegrenzung. Ein bestätigter Tab kann bis zu einer Stunde einen Zugriffsschlüssel im Sitzungsspeicher deines Browsers halten. '
                    'Einen bereits freiwillig gemerkten Tagesausgaben-Zugang kannst du erneut nutzen.</p>'
                    '<p>Wir speichern die Angaben solange, wie sie für den Zugang und den Nachweis der Einwilligung benötigt werden. '
                    'Du kannst deine Einwilligung für die Zukunft widerrufen oder Löschung verlangen: '
                    '<a href="mailto:philipp.l.paulik@gmail.com">philipp.l.paulik@gmail.com</a>.</p>')
            end=s.find('</article>')
            if end<0: raise ValueError('Missing privacy article for PDF access')
            privacy.write_text(s[:end]+detail+s[end:],encoding='utf-8')
    sitemap=out/'sitemap.xml'
    if sitemap.is_file():
        s=sitemap.read_text()
        if 'https://intelligenz-welt.de/archiv/</loc>' not in s:sitemap.write_text(s.replace('</urlset>','<url><loc>https://intelligenz-welt.de/archiv/</loc></url></urlset>'))

def protect_confirmation(out):
    # This route receives a sensitive confirmation fragment. No analytics, consent widgets,
    # ad scripts or unrelated executable code are needed here.
    p=Path(out)/'workbook-bestaetigen/index.html'
    if not p.is_file():return
    s=p.read_text()
    m=re.search(r'<main class="w iw-wb-page".*?</main>',s,re.S)
    if not m:raise ValueError('Missing workbook confirmation markup')
    p.write_text("""<!doctype html><html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,follow"><meta name="referrer" content="no-referrer">
<link rel="canonical" href="https://intelligenz-welt.de/workbook-bestaetigen/">
<title>PDF-Zugang bestätigen | Intelligenz Welt</title>
<link rel="stylesheet" href="/assets/workbooks/workbooks.css?v=archive-20261207-v1">
<style>body{font:16px/1.6 system-ui,sans-serif;margin:0;color:#142941}header,footer{max-width:1090px;margin:auto;padding:14px 24px}header{font-weight:bold;border-bottom:1px solid #d5e0ec}a{color:#145caa}.w{max-width:1090px;margin:auto;box-sizing:border-box}</style>
<script defer src="/assets/workbooks/workbooks.js?v=archive-20261207-v1"></script>
</head><body><header><a href="/">Intelligenz Welt</a></header>"""+
m.group(0)+"""<footer><a href="/impressum/">Impressum</a> · <a href="/datenschutz/#workbooks-und-archiv-pdf-zugang">Datenschutz</a></footer></body></html>""",encoding='utf-8')
