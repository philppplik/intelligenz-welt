"""Static advertiser landing for Intelligenz Welt. Does not enable ads or analytics."""

from html import escape
from datetime import date
import json
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree


def _article_inventory(out):
    """Count unique canonical article paths, never visits or impressions."""
    try:
        root = ElementTree.parse(Path(out) / "sitemap.xml").getroot()
    except (OSError, ValueError, ElementTree.ParseError):
        return 0
    paths = set()
    for entry in root:
        if entry.tag.rsplit("}", 1)[-1] != "url":
            continue
        for field in entry:
            if field.tag.rsplit("}", 1)[-1] != "loc" or not field.text:
                continue
            try:
                url = urlsplit(field.text.strip())
            except ValueError:
                continue
            path = url.path.rstrip("/")
            if (
                url.scheme == "https"
                and url.hostname == "intelligenz-welt.de"
                and not (url.query or url.fragment)
                and path.startswith("/artikel/")
                and len(path.split("/")) == 3
            ):
                paths.add(path)
    return len(paths)


def _search_visibility(file=None, today=None):
    """Render a short-lived, explicitly scoped snapshot; omit stale or invalid data."""
    file = file or Path(__file__).resolve().parent.parent / "content" / "iw-suchsichtbarkeit.json"
    today = today or date.today()
    try:
        row = json.loads(file.read_text(encoding="utf-8"))
        if row["source"] != "google-search-console-web":
            return ""
        start, end, checked = (date.fromisoformat(row[k]) for k in ("from", "to", "reviewed"))
        views, clicks = row["impressions_approx"], row["search_clicks"]
        if (end-start).days != 27 or not start <= end <= checked <= today or (today-end).days > 45:
            return ""
        if any(type(n) is not int or n < 0 for n in (views, clicks)) or views == 0:
            return ""
    except (OSError, KeyError, TypeError, ValueError):
        return ""
    nice = lambda x: f"{x:,}".replace(",", ".")
    display_date = lambda d: f"{d.day:02}.{d.month:02}.{d.year}"
    return f'''<section class="iw-ads-visibility" aria-labelledby="iw-ads-search-proof">
      <div>
        <h2 id="iw-ads-search-proof">Sichtbarkeit in der Google-Suche</h2>
        <p><time datetime="{start}">{display_date(start)}</time> bis <time datetime="{end}">{display_date(end)}</time> · 28 Tage</p>
        <p class="iw-ads-data-source">Quelle: Google Search Console, Websuche. Das sind keine Besucherzahlen oder Anzeigenkontakte.</p>
      </div>
      <dl>
        <div><dt>Google-Impressionen, gerundet</dt><dd>{nice(views)}</dd></div>
        <div><dt>Klicks aus der Google-Suche</dt><dd>{nice(clicks)}</dd></div>
      </dl>
    </section>'''


def advertiser_page(out, mailto):
    """Return a single main fragment; the caller attaches the scoped stylesheet."""
    href = escape(mailto("ad"), quote=True)
    total = _article_inventory(out)
    visibility = _search_visibility()
    inventory = ""
    if total:
        shown = f"{total:,}".replace(",", ".")
        unit = "Artikel" if total == 1 else "Artikel"
        inventory = (
            f'<p class="iw-ads-inventory"><strong>{shown} {unit}</strong> in der '
            'Artikel-Sitemap zum Zeitpunkt der Seitenerstellung. Das ist der '
            'redaktionelle Bestand, keine Reichweitenzahl.</p>'
        )
    return f"""
<main id="main-content" class="iw-ads">
  <section class="iw-ads-hero" aria-labelledby="iw-ads-title">
    <div class="iw-ads-wrap iw-ads-hero-grid">
      <div class="iw-ads-hero-copy">
        <h1 id="iw-ads-title">Werben im KI-Magazin<span>.</span></h1>
        <p>Dein Angebot hilft Menschen, KI sinnvoll einzusetzen? Wir prüfen, ob eine klar gekennzeichnete Platzierung zu einem passenden Artikel oder zur Startseite von Intelligenz Welt passt.</p>
        <div class="iw-ads-actions">
          <a class="iw-ads-button" href="{href}">Kooperation anfragen <span aria-hidden="true">↗</span></a>
          <a class="iw-ads-secondary" href="#iw-ads-placement">Platzierung ansehen <span aria-hidden="true">↓</span></a>
        </div>
      </div>
      <figure class="iw-ads-mock" id="iw-ads-placement">
        <div class="iw-ads-mock-head"><span>Anzeigenplatz</span></div>
        <div class="iw-ads-mock-article"><span>Redaktioneller Artikel</span><div aria-hidden="true"></div><div aria-hidden="true"></div></div>
        <div class="iw-ads-mock-card">
          <div class="iw-ads-mock-thumb" aria-hidden="true"><span></span><span></span><span></span></div>
          <div><span class="iw-ads-mock-label">Anzeige</span><strong>Ein Tool für deine KI-Workflows</strong><p>Kurzer Angebotstext und Link zur Zielseite.</p><span class="iw-ads-mock-link">Angebot ansehen ↗</span></div>
        </div>
        <figcaption>Beispiel für einen Anzeigenplatz nach einem Artikel.</figcaption>
      </figure>
    </div>
  </section>

  <div class="iw-ads-wrap">
    {visibility}
    <section class="iw-ads-section" aria-labelledby="iw-ads-fit">
      <h2 id="iw-ads-fit">Wann eine Kooperation passt</h2>
      <div class="iw-ads-grid iw-ads-grid-three">
        <article class="iw-ads-box"><span class="iw-ads-index" aria-hidden="true">01</span><h3>KI-Tools und Software</h3><p>Zum Beispiel ein Tool für Recherche, lokale Modelle oder kreative Arbeit, das zu einem Thema aus dem Magazin passt.</p></article>
        <article class="iw-ads-box"><span class="iw-ads-index" aria-hidden="true">02</span><h3>Weiterbildung und Veranstaltungen</h3><p>Ein Workshop, Kurs oder Fachtermin mit nachvollziehbarem Programm und transparenten Konditionen.</p></article>
        <article class="iw-ads-box"><span class="iw-ads-index" aria-hidden="true">03</span><h3>Produkte und Launches</h3><p>Ein konkretes Angebot für Menschen, die mit KI arbeiten. Wir prüfen, ob Thema und Zielseite zum redaktionellen Umfeld passen.</p></article>
      </div>
    </section>

    <section class="iw-ads-section iw-ads-split" aria-labelledby="iw-ads-what">
      <div><h2 id="iw-ads-what">Sichtbarkeit buchen.<br>Keine Bewertung kaufen.</h2><p>Geplant ist ein abgegrenzter Hinweis nach dem redaktionellen Inhalt. Pro Seite ist höchstens eine direkte Kampagne vorgesehen. Ungebuchte Plätze bleiben unsichtbar.</p><a class="iw-ads-text-link" href="/werbung/">Unsere Regeln für Werbung und Affiliate-Links <span aria-hidden="true">↗</span></a></div>
      <dl class="iw-ads-spec">
        <div><dt>Platzierung</dt><dd>Ein thematisch passender Artikel oder die Startseite, je nach Vereinbarung.</dd></div>
        <div><dt>Inhalt</dt><dd>Kennzeichnung „Anzeige“, ein kurzer Text, ein Motiv sofern vereinbart und ein Link zur Zielseite.</dd></div>
        <div><dt>Abstimmung</dt><dd>Vorschau, Laufzeit, Preis und mögliche Auswertung werden vorab individuell vereinbart.</dd></div>
      </dl>
    </section>

    <section class="iw-ads-section" aria-labelledby="iw-ads-context">
      <h2 id="iw-ads-context">Das redaktionelle Umfeld</h2>
      <p class="iw-ads-lead">Sieh dir an, wie Intelligenz Welt KI-Entwicklungen einordnet und Werbung kennzeichnet.</p>
      {inventory}
      <div class="iw-ads-grid iw-ads-grid-three">
        <a class="iw-ads-box iw-ads-proof" href="/artikel/"><strong>Redaktionelle Artikel <span aria-hidden="true">↗</span></strong><span>Analysen und Praxisbeiträge mit Quellen.</span></a>
        <a class="iw-ads-box iw-ads-proof" href="/modelle/"><strong>Modell-Radar <span aria-hidden="true">↗</span></strong><span>Ein Überblick über Modelle und ihre Aufgaben.</span></a>
        <a class="iw-ads-box iw-ads-proof" href="/artikel/coding-agenten-alltag-setup-grenzen-review-pflicht/"><strong>Kennzeichnung im Artikel <span aria-hidden="true">↗</span></strong><span>Der HOL-Guard-Abschnitt zeigt die Kennzeichnung eines Affiliate-Links. Er ist kein Beispiel für gemessene Kampagnenleistung.</span></a>
      </div>
    </section>

    <section class="iw-ads-section iw-ads-split" aria-labelledby="iw-ads-metrics">
      <div><h2 id="iw-ads-metrics">Was sich messen lässt</h2><p>Falls eine Auswertung vereinbart ist, legen wir vorab fest, welche Ereignisse technisch und datenschutzrechtlich erfasst werden können. Ohne messbare Daten nennen wir keine Zahlen.</p></div>
      <dl class="iw-ads-spec">
        <div><dt>Einblendung</dt><dd>Eine messbare Anzeige des Werbeplatzes nach der vereinbarten Zählregel. Eine geladene Artikelseite allein ist noch kein Sichtkontakt mit der Anzeige.</dd></div>
        <div><dt>Klick</dt><dd>Ein erfasstes Anklicken des Anzeigenlinks. Das ist weder ein bestätigter Seitenbesuch beim Anbieter noch ein Verkauf.</dd></div>
        <div><dt>Keine Garantie</dt><dd>Einwilligung, blockierte Messung und unvollständige Daten begrenzen die Aussagekraft. Wir garantieren keine Reichweite, Klickzahl oder Verkäufe.</dd></div>
      </dl>
    </section>

    <section class="iw-ads-close" aria-labelledby="iw-ads-contact">
      <div><h2 id="iw-ads-contact">Was möchtest du zeigen?</h2><p>Schick uns Unternehmen, Ziel-URL, Thema und gewünschten Zeitraum. Ein Budgetrahmen ist optional. Erst eine gesonderte Vereinbarung macht daraus eine Buchung.</p></div>
      <a class="iw-ads-button" href="{href}">Kooperation per E-Mail anfragen <span aria-hidden="true">↗</span></a>
    </section>
  </div>
</main>"""

