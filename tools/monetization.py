#!/usr/bin/env python3
"""Final, idempotent static postprocessor. Does not load any remote resource."""
import sys, json, pathlib, html, re, hashlib
from urllib.parse import quote, urlparse
from iw_ads_offer import advertiser_page
ROOT = pathlib.Path(__file__).resolve().parent.parent
E = lambda text: html.escape(str(text), quote=True)

def validate(cfg):
    if cfg['advertising']['enabled']:
        raise ValueError('AdSense is locked: integrate and test a Google-certified TCF CMP first')
    if cfg['analytics']['enabled']:
        if cfg['analytics']['provider'] != 'ga4' or not re.fullmatch(r'G-[A-Z0-9]+', cfg['analytics']['measurementId']):
            raise ValueError('An approved GA4 property ID is required')
        if not cfg['analytics'].get('activationApproved'):
            raise ValueError('Owner activation approval required')
        if cfg['analytics'].get('eventRetentionMonths') != 14 or cfg['analytics'].get('cookieLifetimeDays') != 180 or cfg['analytics'].get('resetRetentionOnActivity') is not False:
            raise ValueError('Reviewed profile: 14-month event retention, 180-day fixed cookies, no activity reset')
        a = cfg['analytics']
        for k in ('excludePaths','downloadAllowlist','outboundAllowlist','toolUsageAllowlist'):
            if not isinstance(a.get(k, []), list) or not all(isinstance(x, str) for x in a.get(k, [])):
                raise ValueError('Analytics allowlists must be lists of regex strings: '+k)
            for x in a.get(k, []): re.compile(x)
        if not isinstance(a.get('contentGroups', {}), dict) or not all(isinstance(k2, str) and isinstance(v, str) for k2, v in a.get('contentGroups', {}).items()):
            raise ValueError('contentGroups must map path regexes to group names')
        for v in a.get('contentGroups', {}).values(): re.compile(v)
        cv = a.get('campaignValues', {})
        if not isinstance(cv, dict) or not all(isinstance(v, list) and all(isinstance(x, str) for x in v) for v in cv.values()):
            raise ValueError('campaignValues must map keys to lists of fixed values')
        if a.get('attribution', 'cleaned') != 'cleaned':
            raise ValueError('Only cleaned attribution (domain-only referrer) is approved')
        if not cfg['analytics'].get('privacyReviewed'):
            raise ValueError('Update privacy/cookies, processor agreement, retention and settings before activation')
    if cfg['metrics']['enabled'] and not cfg['analytics']['enabled']:
        raise ValueError('No collector selected: local events alone are not an aggregate metrics system')
    if len(cfg['spots']) > 1:
        raise ValueError('Unobtrusive v1: at most one direct campaign')
    for s in cfg['spots']:
        if not re.fullmatch(r'[a-z0-9-]{1,80}', s['id']): raise ValueError('Invalid spot ID')
        if s['kind'] not in ('sponsored', 'affiliate'): raise ValueError('Unknown campaign type')
        if not all(s.get(x) for x in ('sponsor','title','description','url')): raise ValueError('Missing campaign disclosure')
        u = urlparse(s['url'])
        if not (u.scheme == 'https' and u.netloc and not u.username) and not (s['url'].startswith('/artikel/') and not u.netloc): raise ValueError('Use verified HTTPS or local article destination')
        if s['url'].startswith('/artikel/'): raise ValueError('Paid article promotion needs article/list label integration and individual review before activation')
        if not s.get('approved'): raise ValueError('Campaign recipient, wording and destination must be approved')
    return cfg

PANEL = '''<section id="iw-consent" class="iw-consent" role="region" aria-labelledby="iw-consent-title" aria-describedby="iw-consent-intro" hidden>
<div class="iw-consent-head">
<div class="iw-consent-mark" aria-hidden="true"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s7-3.5 7-10V5l-7-3-7 3v7c0 6.5 7 10 7 10Z"/><path d="m9 12 2 2 4-4"/></svg></div>
<div><h2 id="iw-consent-title">Datenschutzeinstellungen</h2>
<p id="iw-consent-intro">IW funktioniert ohne optionale Cookies. Statistik mit Google Analytics ist freiwillig. Externe Werbedienste sind aus.</p></div>
</div>
<div class="iw-consent-actions"><button type="button" class="iw-consent-main" data-consent="reject">Alle ablehnen</button><button type="button" class="iw-consent-main" data-consent="all">Alle akzeptieren</button></div>
<details class="iw-consent-details" id="iw-consent-details"><summary>Einstellungen anpassen</summary>
<fieldset><legend>Dienste im Überblick</legend>
<label><input type="checkbox" checked disabled><span><strong>Notwendig</strong><small>Merkt sich deine Datenschutzauswahl. Kein Tracking.</small></span></label>
<label><input type="checkbox" id="iw-statistics"><span><strong>Statistik</strong><small>Seitenaufrufe und Interaktionen. Derzeit aus.</small></span></label>
<label><input type="checkbox" id="iw-advertising"><span><strong>Werbung</strong><small>AdSense und Werbedienste. Derzeit aus.</small></span></label>
</fieldset><button type="button" class="iw-consent-secondary" data-consent="save">Auswahl speichern</button></details>
<p class="iw-consent-foot"><a href="/datenschutz/">Datenschutz</a><a href="/cookies/">Cookie-Details</a><span>Im Footer jederzeit änderbar.</span></p></section>'''

def mailto(kind):
    body = 'Hallo Philipp,\n\nich interessiere mich für: '+kind+'\n\nUnternehmen / Website:\nBeworbener Artikel oder Ziel-URL:\nThema und Zielgruppe:\nGewünschter Zeitraum:\nOptionaler Budgetrahmen:\nHinweise / Kontakt:\n\nMir ist klar: Die Anfrage ist keine Buchung.\n'
    return 'mailto:philipp.l.paulik@gmail.com?subject=' + quote('Werbeanfrage Intelligenz Welt: '+kind) + '&body=' + quote(body)

def ga4_disclosure(active):
    status = 'Google Analytics 4: Statistik mit Einwilligung' if active else 'Google Analytics 4: vorbereitet, noch nicht aktiv'
    intro = 'Die folgende Konfiguration wird nur nach Ihrer Statistik-Einwilligung eingesetzt.' if active else 'Google Analytics 4 ist ausgewählt, aber noch nicht aktiviert. Die folgenden Angaben beschreiben die vorbereitete Konfiguration, nicht eine bereits laufende Verarbeitung. Vor Aktivierung werden die tatsächlichen Kontoeinstellungen und Vertragsgrundlagen geprüft.'
    return '<section aria-labelledby="iw-ga4-heading"><h2 id="iw-ga4-heading">'+status+'</h2><p>'+intro+'</p>'+GA4_DETAILS+'</section>'

GA4_DETAILS = '''<h3>Anbieter und Zweck</h3><p>Google Analytics 4 ist ein Dienst von Google. Vertragspartner nach den deutschen Google-Analytics-Nutzungsbedingungen ist Google Ireland Limited, Gordon House, Barrow Street, Dublin 4, Irland; Google LLC, 1600 Amphitheatre Parkway, Mountain View, CA 94043, USA, und weitere Auftragsverarbeiter können an der Verarbeitung beteiligt sein. Zweck ist die statistische Auswertung von Seitenaufrufen und Interaktionen. Werbung, Google Signals, User-ID, personalisierte Anzeigen und Verknüpfungen mit Google Ads sind nicht Teil dieser Konfiguration. Enhanced Measurement ist in der Property ausgeschaltet.</p>
<h3>Was wir mit Ihrer Einwilligung messen</h3><ul><li>Seitenaufrufe, einschließlich der Inhaltsgruppe der Seite (zum Beispiel Artikel oder Modellprofil)</li><li>Lesetiefe in Stufen (25, 50, 75 und 90 Prozent der Seite)</li><li>Ihre Herkunft als Domain (zum Beispiel google.com) sowie vorher von uns festgelegte Kampagnenkennungen; die vollständige Herkunftsadresse und sonstige Adressbestandteile werden nicht übertragen</li></ul>
<h3>Was wir nicht erfassen</h3><p>Eingaben in Formulare, Suchbegriffe, E-Mail-Adressen, vollständige Internetadressen, Werbeprofile und eine seitenübergreifende Wiedererkennung Ihrer Person. Eine Verknüpfung mit Werbediensten und Google Signals ist deaktiviert. Es werden keine Namen oder E-Mail-Adressen als Ereignisparameter gesendet.</p>
<h3>Einwilligung und Daten</h3><p>Rechtsgrundlagen sind Ihre freiwillige Einwilligung nach Art. 6 Abs. 1 lit. a DSGVO und für das Speichern beziehungsweise Auslesen auf Ihrem Gerät § 25 Abs. 1 TDDDG. Ohne Statistik-Einwilligung laden wir den Google-Tag nicht und senden auch keine cookielosen Ablehnungs-Pings (Basic Consent Mode). Lesen und Suche bleiben möglich. Bei Einwilligung können Seitenpfad, Seitentitel, Zeitpunkte, technische Browser-/Geräteinformationen, grobe Standortinformationen und eine pseudonyme Cookie-Kennung verarbeitet werden. Standortinformationen sehen wir nur auf Länder- und Gerätekategorie-Ebene; die detailliertere Standort- und Geräteerfassung von Google Analytics haben wir deaktiviert. Beim Verbindungsaufbau wird Ihre IP-Adresse an Google übermittelt; Google beschreibt für GA4, dass einzelne IP-Adressen nicht protokolliert oder gespeichert werden. Das ist keine Zusage vollständiger Anonymität.</p>
<h3>Cookies und Speicherdauer</h3><p>GA4 kann die First-Party-Cookies _ga und _ga_&lt;Kennung&gt; verwenden. Sie gelten nur auf dieser Domain (kein Domain-übergreifendes Cookie). Wir begrenzen ihre Laufzeit auf 180 Tage und verlängern sie nicht mit jedem Besuch; Browser können sie früher löschen. Die eingestellte Property-Aufbewahrung für nutzer- und ereignisbezogene Daten beträgt 14 Monate, ohne Zurücksetzen bei neuer Aktivität. Diese Einstellung betrifft nicht automatisch alle bereits aggregierten Standardberichte. Google weist darauf hin, dass Änderungen der Aufbewahrung bis zu 24 Stunden brauchen können.</p>
<h3>Drittlandübermittlung und Auftragsverarbeitung</h3><p>Eine Verarbeitung in den USA und anderen Ländern außerhalb des EWR ist möglich. Für dieses Analytics-Konto wurden am 19. Oktober 2026 die Google Ads Data Processing Terms als Vereinbarung zur Auftragsverarbeitung nach Art. 28 DSGVO akzeptiert. Google LLC ist im offiziellen Register als aktiver Teilnehmer des EU-US Data Privacy Framework aufgeführt (geprüft am 19. Oktober 2026). Für davon erfasste Übermittlungen in die USA dient der entsprechende Angemessenheitsbeschluss als Grundlage. Soweit erforderlich, sehen Googles Datenverarbeitungsbedingungen ergänzend Standardvertragsklauseln vor. Andere Drittländer können ein anderes Datenschutzniveau haben; Statistik-Einwilligung beseitigt dieses Risiko nicht.</p>
<h3>Widerruf</h3><p>Öffnen Sie jederzeit „Datenschutzeinstellungen“ im Footer und wählen Sie „Alle ablehnen“ oder deaktivieren Sie Statistik. Der Widerruf gilt für die Zukunft. Weitere Statistik-Ereignisse werden gestoppt, bekannte GA-Cookies auf dieser Domain soweit technisch zugänglich entfernt und die Seite ohne Tag neu geladen. Bereits rechtmäßig verarbeitete Daten werden dadurch nicht automatisch rückwirkend gelöscht. Für Auskunft oder Löschung kontaktieren Sie philipp.l.paulik@gmail.com.</p>
<p>Weitere Informationen: <a href="https://policies.google.com/privacy?hl=de" rel="noopener">Google-Datenschutzerklärung</a>, <a href="https://support.google.com/analytics/answer/11397207" rel="noopener">GA4-Cookies</a>, <a href="https://support.google.com/analytics/answer/7667196" rel="noopener">Datenaufbewahrung</a>, <a href="https://privacy.google.com/businesses/processorterms/" rel="noopener">Google-Datenverarbeitungsbedingungen</a>, <a href="https://www.dataprivacyframework.gov/participant/5780" rel="noopener">DPF-Registereintrag Google LLC</a>, <a href="https://www.google.com/analytics/terms/de.html" rel="noopener">Analytics-Nutzungsbedingungen</a>.</p>'''

def main(out):
    out = pathlib.Path(out); cfg = validate(json.loads((ROOT/'content/monetization.json').read_text()))
    asset = out/'assets/monetization'; asset.mkdir(parents=True,exist_ok=True)
    assets = {}
    for name, src in {'consent.css': ROOT/'tools/monetization/consent.css',
                      'consent.js': ROOT/'tools/monetization/consent.js',
                      'advertiser.css': ROOT/'tools/iw_ads_offer.css'}.items():
        raw = src.read_bytes()
        stem, suffix = name.rsplit('.', 1)
        filename = f'{stem}-{hashlib.sha256(raw).hexdigest()[:12]}.{suffix}'
        (asset/filename).write_bytes(raw)
        (asset/name).write_bytes(raw)  # Keep the old URL for previously cached HTML.
        assets[name] = filename
    base = (out/'impressum/index.html').read_text()
    head = base[:base.index('</header>')+len('</header>')]
    # Preserve existing menu/search script, not the imprint body.
    tail = base[base.index('</header>')+len('</header>'):]
    if tail.startswith('<script>'): head += tail[:tail.index('</script>')+len('</script>')]
    foot = base[base.index('<footer'):]
    h = re.sub(r'<title>.*?</title>','<title>Werben im KI-Magazin | Intelligenz Welt</title>',head,flags=re.S)
    h = re.sub(r'<meta (?:property="og:(?:title|description|url|type)"|name="description")[^>]*>', '', h)
    h = re.sub(r'<link rel="canonical"[^>]*>','<link rel="canonical" href="https://intelligenz-welt.de/werben/">',h)
    h = h.replace('</head>','<meta name="description" content="Werben bei Intelligenz Welt: passende Platzierungen für KI-Produkte und Angebote, eine Anzeigenvorschau und eine unverbindliche Anfrage."><meta property="og:title" content="Werben im KI-Magazin | Intelligenz Welt"><meta property="og:url" content="https://intelligenz-welt.de/werben/"><link rel="stylesheet" href="/assets/monetization/'+assets["advertiser.css"]+'"></head>')
    (out/'werben').mkdir(exist_ok=True); (out/'werben/index.html').write_text(h+advertiser_page(out, lambda _: mailto("Kooperation"))+foot)
    # Dynamic provider wording must be reviewed with the actual provider; preparation stays literal/off.
    panel = PANEL
    active = cfg['analytics']['enabled']
    if not active:
        panel = panel.replace('Statistik mit Google Analytics ist freiwillig.', 'Statistik ist derzeit aus.')
    if active:
        panel = panel.replace('Statistik und Werbung sind noch nicht aktiviert.', 'Google Analytics 4 ist für freiwillige Statistik verfügbar. Werbung bleibt aus.').replace('Seitenaufrufe und Interaktionen. Derzeit aus.', 'Google Analytics 4 (Google Ireland / Google LLC): Seitenaufrufe und Interaktionen, Cookies bis 180 Tage; Datenübermittlung in die USA möglich. Nur nach Zustimmung.')

    config = '<script type="application/json" id="iw-monetization-config">'+json.dumps(cfg,ensure_ascii=True).replace('<','\\u003c')+'</script>'
    extra = panel+config+'<script src="/assets/monetization/'+assets['consent.js']+'" defer></script>'
    spot = ''
    for s in cfg['spots']:
        label = 'Anzeige · '+('Affiliate' if s['kind']=='affiliate' else 'Gesponsert')
        notice = '<p>Affiliate-Link: Bei einem Kauf über diesen Link können wir eine Provision erhalten.</p>' if s['kind']=='affiliate' else ''
        spot += '<aside class="iw-commercial" aria-label="Anzeige" data-iw-spot="%s"><span class="iw-label">%s · Auftraggeber: %s</span><h2>%s</h2><p>%s</p>%s<a class="iw-button" data-iw-promotion href="%s" rel="sponsored nofollow noopener">Angebot ansehen</a></aside>' % (E(s['id']),E(label),E(s['sponsor']),E(s['title']),E(s['description']),notice,E(s['url']))
    for f in out.rglob('*.html'):
        t = f.read_text()
        if 'id="iw-monetization-config"' in t or '</body>' not in t: continue
        # Printable reports deliberately do not acquire a consent UI or commercial content.
        if f.parent.name=='berichte' and f.name!='index.html': continue
        t = t.replace('</head>','<link rel="stylesheet" href="/assets/monetization/'+assets['consent.css']+'"></head>',1)
        if '<a href="/kontakt/">Kontakt</a>' in t:
            t = t.replace('<a href="/kontakt/">Kontakt</a>','<a href="/kontakt/">Kontakt</a><a href="/werben/">Werben &amp; Kooperationen</a><a href="/werbung/">Werbung &amp; Affiliate</a><a href="/cookies/">Cookies &amp; Einstellungen</a><button type="button" class="iw-consent-open" data-iw-consent-open>Datenschutzeinstellungen</button><span id="iw-consent-status" class="sr" role="status"></span>',1)
        if spot and (f==out/'index.html' or f.parent.parent.name=='artikel'):
            at = t.find('<footer')
            t = t[:at]+'<div class="w">'+spot+'</div>'+t[at:]
        if f.parent.name in ('datenschutz','cookies') and f.name=='index.html':
            t = t.replace('</article>', ga4_disclosure(active)+'</article>',1)
        if active:
            t = t.replace('Derzeit ist keiner dieser Dienste aktiviert.', 'Google Analytics 4 ist nur mit Statistik-Einwilligung verfügbar; externe Werbedienste bleiben aus.')
            t = t.replace('Eine spätere Auswertung kann nur tatsächlich gemessene, freigegebene Daten abdecken.', 'Die Statistik erfasst nur tatsächlich gemessene Daten nach Einwilligung und ist keine vollständige Reichweitenmessung.')
            t = t.replace('Aktuell sind keine Werbe- oder Statistikdienste aktiviert.', 'Google Analytics 4 wird nur nach Statistik-Einwilligung geladen. Externe Werbung bleibt aus.')
            t = t.replace('Aktuell sind Google AdSense, Affiliate-Netzwerke und Statistikdienste nicht aktiviert.', 'Google AdSense und Affiliate-Netzwerke sind nicht aktiviert. Google Analytics 4 wird nur mit Statistik-Einwilligung eingesetzt.')
            t = t.replace('Statistik- und Werbedienste sind derzeit ausgeschaltet.', 'Externe Werbedienste bleiben ausgeschaltet. Google Analytics 4 ist ausschließlich mit Statistik-Einwilligung verfügbar.')
            t = t.replace('Es ist noch kein Statistikdienst aktiviert. Es werden keine Analytics-Cookies und keine Analytics-Anfragen gesendet. Die vorbereitete Statistikoption ist deshalb nicht auswählbar. Vor einer Aktivierung werden Anbieter, Datenarten, Zwecke, Speicherdauer und mögliche Übermittlungen hier und in der Datenschutzerklärung konkret benannt. Optionale Statistik erfordert eine eigene freiwillige Einwilligung.', 'Google Analytics 4 wird nur nach Ihrer freiwilligen Statistik-Einwilligung geladen. Bei Ablehnung werden keine Google-Tags geladen und keine Statistik-Anfragen gesendet. Die Details stehen im Abschnitt Google Analytics 4 auf dieser Seite.')
            t = t.replace('Diese Website nutzt derzeit keine Analyse- oder Werbedienste', 'Diese Website nutzt Google Analytics 4 nur nach Ihrer Statistik-Einwilligung, aber keine externen Werbedienste')
            t = t.replace('Alle optionalen Dienste sind ausgeschaltet.', 'Ohne Einwilligung bleibt Statistik ausgeschaltet. Externe Werbung bleibt unabhängig davon aus.')
            t = t.replace('Derzeit sind Google Analytics, Google AdSense und Affiliate-Netzwerke nicht eingebunden. Es werden weder Google-Tags noch ein Tag Manager vorgeladen.', 'Google Analytics 4 wird nur nach Statistik-Einwilligung geladen. Google AdSense und Affiliate-Netzwerke sind nicht eingebunden. Vor der Einwilligung werden keine Google-Tags vorgeladen; ein Tag Manager wird nicht verwendet.')
            t = t.replace('Statistik: derzeit aus', 'Statistik: nur mit Einwilligung')
            t = t.replace('Stand: 19. Oktober 2026, Vorbereitung ohne aktive Statistik- oder Werbedienste.', 'Stand: 19. Oktober 2026. Statistik nur mit Einwilligung; Werbedienste aus.')
        t = t.replace('</body>',extra+'</body>',1); f.write_text(t)
    p = out/'sitemap.xml'; xml=p.read_text()
    if 'https://intelligenz-welt.de/werben/' not in xml: p.write_text(xml.replace('</urlset>','<url><loc>https://intelligenz-welt.de/werben/</loc></url></urlset>'))
    print('Monetization: consent-gated analytics '+('available' if active else 'off')+'; advertising off; advertiser page generated')

if __name__=='__main__': main(sys.argv[1])
