"""Set one normalized Intelligenz Welt snapshot in four Vivliostyle layouts.

The renderer reads only local inputs and assets; it doesn't publish or dispatch.
The existing daily/public release hooks remain the only delivery paths.
"""
from collections import Counter
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo
import argparse
import html
import json
import os
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).parent
U = "https://intelligenz-welt.de"
BERLIN = ZoneInfo("Europe/Berlin")
TITLES = {"daily": "Tagesausgabe", "weekly": "Wochenausgabe", "radar": "Modell-Radar", "news": "KI-News"}
EDITION = {
    "daily": {"deck": "KI-Nachrichten und Einordnungen des Tages", "number": "01", "photo": 0,
              "lens": "Themen des Tages", "list": "Weitere Meldungen", "count": "Beiträge",
              "method": "Eigene Beiträge und Nachrichtenüberblicke von Intelligenz Welt. Gezeigt wird eine Auswahl der Texte des gewählten Berliner Kalendertags."},
    "weekly": {"deck": "Sieben Tage KI, sortiert zum Nachlesen", "number": "02", "photo": 1,
               "lens": "Die Woche im Kalender", "list": "Weitere Beiträge der Woche", "count": "Beiträge",
               "method": "Eigene Beiträge von Intelligenz Welt im Berliner ISO-Wochenfenster. Diese PDF-Ausgabe verwendet keinen Newsletter-Versandschlusstermin."},
    "radar": {"deck": "Modelle, Trends und dokumentierte Eigenschaften", "number": "03", "photo": 3,
              "lens": "Was das Radar erfasst", "list": "Modelle im Detail", "count": "Modelle",
              "method": "Momentaufnahme des Hugging-Face-Modellfeeds in der dokumentierten Reihenfolge. Downloads und Likes sind Abruf- und Beliebtheitszähler, kein Qualitätsbenchmark."},
    "news": {"deck": "Schlagzeilen mit Originalquellen", "number": "04", "photo": 2,
             "lens": "Quellen auf einen Blick", "list": "Schlagzeilen im Überblick", "count": "Schlagzeilen",
             "method": "Automatisch ausgewählte, verlinkte Schlagzeilen aus öffentlichen Medienfeeds. Es werden keine Fremdtexte nachgedruckt. Rechte verbleiben bei den jeweiligen Quellen."},
}
CATS = {"analyse": "Analyse", "artikel": "Artikel", "agenten": "Agenten", "betrieb": "Betrieb",
        "modelle": "Modelle", "praxis": "Praxis", "trends": "Trends", "forschung": "Forschung",
        "politik": "Politik", "sicherheit": "Sicherheit", "ueberblick": "Überblick",
        "unternehmen": "Unternehmen", "technik": "Technik", "wirtschaft": "Wirtschaft",
        "tools": "Werkzeuge", "wissen": "Wissen", "basis": "Grundlagen"}
TASKS = {"image-text-to-text": "Bild & Text zu Text", "text-generation": "Textgenerierung",
         "text-to-image": "Text zu Bild", "text-to-video": "Text zu Video", "image-to-video": "Bild zu Video",
         "automatic-speech-recognition": "Spracherkennung", "text-to-speech": "Text zu Sprache",
         "feature-extraction": "Merkmalsextraktion", "image-to-text": "Bild zu Text",
         "sentence-similarity": "Textähnlichkeit", "any-to-any": "Multimodal",
         "image-to-image": "Bild zu Bild", "video-to-text": "Video zu Text"}
DAYS = ("Mo", "Di", "Mi", "Do", "Fr", "Sa", "So")


def e(value):
    return html.escape(str(value if value is not None else ""), quote=True)


def plain(value, limit=230):
    s = " ".join(str(value or "").split())
    if len(s) <= limit:
        return s
    word = s[:limit-1].rsplit(" ", 1)[0] if " " in s[:limit-1] else s[:limit-1]
    return word + "…"


def clean(value, limit=230):
    return e(plain(value, limit))


def safe_url(value):
    if not isinstance(value, str) or not value or len(value) > 1600:
        return ""
    if any(c.isspace() or c in '\\<>"' for c in value):
        return ""
    try:
        split = urlsplit(value)
        return value if split.scheme == "https" and split.hostname and split.username is None and split.password is None else ""
    except ValueError:
        return ""


def href(value):
    return e(safe_url(value))


def parse_stamp(value):
    if not isinstance(value, str):
        return None
    try:
        t = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return t.astimezone(BERLIN) if t.tzinfo else t
    except ValueError:
        return None


def dt(value):
    stamp = parse_stamp(value)
    return stamp.strftime("%d.%m.%Y") if stamp else ""


def clock(value):
    stamp = parse_stamp(value)
    return stamp.strftime("%H:%M") if stamp and stamp.tzinfo else ""


def dated_clock(value):
    stamp = parse_stamp(value)
    if not stamp:
        return ""
    return stamp.strftime("%d.%m.%Y · %H:%M Uhr") if stamp.tzinfo else stamp.strftime("%d.%m.%Y")


def version(data, kind):
    val = data.get("issue_id", "")
    if isinstance(val, str) and re.fullmatch(r"[A-Za-z0-9-]{4,40}", val):
        return val
    stamp = parse_stamp(data.get("generated_at"))
    if not stamp:
        raise ValueError("Ausgabe braucht ein gültiges Erstellungsdatum.")
    return "IW-" + kind + "-" + stamp.strftime("%Y%m%d")


def entries(value):
    if not isinstance(value, list):
        return []
    return [row for row in value
            if (isinstance(row, dict) and isinstance(row.get("title"), str)
                and plain(row["title"], 500) and safe_url(row.get("url")))]


def summary(row, limit):
    return clean(row.get("summary") or row.get("description"), limit)


def category(row):
    cat = row.get("category")
    if row.get("kind") == "ueberblick":
        return "Nachrichtenüberblick"
    return CATS.get(cat, plain(cat, 34).capitalize() or "Redaktion") if isinstance(cat, str) else "Redaktion"


def task(row):
    val = row.get("pipeline_tag")
    return TASKS.get(val, plain(val, 40)) if isinstance(val, str) and val else "Aufgabe nicht ausgewiesen"


def safe_int(value):
    return value if type(value) is int and 0 <= value <= 10**12 else None


def number(value):
    v = safe_int(value)
    return f"{v:,}".replace(",", ".") if v is not None else "–"


def pick(d, kind):
    limit = {"daily": 7, "weekly": 10, "radar": 19, "news": 13}[kind]
    rows = entries(d.get("articles") or d.get("items") or d.get("entries"))
    lead = (entries([d.get("lead")]) or [None])[0] if kind in ("daily", "weekly") else None
    if lead is None and rows and kind in ("daily", "weekly"):
        lead, rows = rows[0], rows[1:]
    if lead:
        rows = [r for r in rows if r["url"] != lead["url"]]
        limit -= 1
    return lead, rows[:limit]


def cover(kind, name, sid, label, count, fallback):
    m = EDITION[kind]
    px = -(m["photo"] % 2)*627
    py = -(m["photo"] // 2)*627
    art = (f'<svg xmlns="http://www.w3.org/2000/svg" aria-hidden="true" viewBox="0 0 627 627" '
           f'preserveAspectRatio="xMidYMid slice"><image href="iw-concepts.jpg" x="{px}" y="{py}" width="1254" height="1254"/></svg>')
    deck = "Hinweise zum verfügbaren Datenstand" if fallback else m["deck"]
    return f'''<section class="cover cover-{kind}"><div class="visual">{art}</div><div class="art-rule" aria-hidden="true"></div>
<div class="front"><div class="mast"><a href="{U}/" class="brand"><img src="iw-logo.svg" alt=""> Intelligenz Welt</a><span>{e(sid)}</span></div>
<header><h1>{e(name)}</h1><p class="deck">{e(deck)}</p></header></div>
<div class="cover-content"><span class="cover-id">{e(label)}</span><strong>{count:02d} {e(m['count'])}</strong></div>
<div class="cover-foot"><span>© Intelligenz Welt</span><span>{m['number']} / AUSGABENFORMAT</span></div></section>'''


def section_head(id_value, label, name, deck="", more_class=""):
    extra = f'<p class="section-deck">{e(deck)}</p>' if deck else ""
    return (f'<section class="sheet {more_class}" id="{id_value}"><div class="chapter"><span>{e(label)}</span></div>'
            f'<h2>{e(name)}</h2>{extra}')


def notice_html(d, limit=3):
    notes = d.get("notices") or ([d["description"]] if d.get("description") else [])
    if not isinstance(notes, list):
        return ""
    valid = [clean(x, 205) for x in notes[:limit] if isinstance(x, str) and x]
    if not valid:
        return ""
    return '<aside class="notice"><b>Hinweis zum Datenstand</b>' + "".join(f"<p>{x}</p>" for x in valid) + "</aside>"


def contents(d, kind, label, all_rows, toc, raw_source_count):
    metrics = [(str(len(all_rows)), EDITION[kind]["count"] + " in dieser Ausgabe")]
    if kind == "weekly":
        dates = {dt(x.get("published_at")) for x in all_rows} - {""}
        metrics.append((str(len(dates)), "Berliner Tage in der Auswahl"))
    elif kind == "radar":
        metrics.append((str(len({task(x) for x in all_rows
                                if x.get("pipeline_tag")})), "Aufgabenarten mit Tag"))
    elif kind == "news":
        metrics.append((str(len({origin(x) for x in all_rows})), "Feed-Kanäle in der Auswahl"))
    else:
        metrics.append((str(sum(1 for x in all_rows if x.get("kind") == "artikel")), "Eigene Artikel in der Auswahl"))
    metrics.append(("01", "Quellen- und Impressumsseite"))
    stats = "".join(f'<div><b>{e(n)}</b><span>{e(l)}</span></div>' for n,l in metrics)
    links = "".join(f'<a href="#{ref}"><span class="toc-key">{i:02d}</span><strong>{e(title)}</strong>'
                    f'<small>{e(deck)}</small></a>' for i,(ref,title,deck) in enumerate(toc,1))
    scope = f'<p class="toc-scope">Gezeigt: {len(all_rows)} von {raw_source_count} verfügbaren Einträgen.</p>' if raw_source_count is not None and raw_source_count > len(all_rows) else ""
    return (section_head("inhalt", label, "Inhalt", more_class="contents") + '<div class="stats">' + stats
            + '</div><nav class="toc" aria-label="Inhaltsverzeichnis">' + links + '</nav>' + scope + notice_html(d,2) + '</section>')


def origin(row):
    source = row.get("source")
    if source and isinstance(source, str):
        return plain(source, 53)
    return urlsplit(safe_url(row.get("url"))).hostname or "Quelle"


def chart(labels, caption):
    if not labels:
        return ""
    max_count = max((value for _,value in labels), default=0) or 1
    rows = []
    for label, value in labels:
        width = round(value / max_count * 100)
        rows.append(f'<div class="bar-row"><span>{e(label)}</span><div class="bar-track"><i style="width:{width}%"></i></div><b>{value}</b></div>')
    return '<figure class="bars"><figcaption>' + e(caption) + "</figcaption>" + "".join(rows) + "</figure>"


def focus(lead, all_rows, kind, label, d):
    when = dt(lead.get("published_at"))
    hour = clock(lead.get("published_at"))
    lead_time = when + (f" · {hour} Uhr" if when and hour else "")
    caption = f'''<div class="focus-top"><span>{e(category(lead))}</span><time>{e(lead_time)}</time></div>'''
    extract = summary(lead, 450)
    lead_copy = f'<p class="focus-copy">{extract}</p>' if extract else ""
    lead_link = f'<a class="focus-link" href="{href(lead["url"])}">Originalartikel bei Intelligenz Welt öffnen →</a>'
    lead_content = f'''<div class="hero-panel">{caption}<h3>{clean(lead['title'],210)}</h3>{lead_copy}{lead_link}</div>'''
    if kind == "daily":
        tally = Counter(category(row) for row in all_rows)
        level = sorted(tally.items(), key=lambda p: (-p[1],p[0]))[:5]
        optional = chart(level, "Häufigste Themen in dieser Ausgabe")
    else:
        seen = Counter(day.weekday() for row in all_rows if (day := parse_stamp(row.get("published_at"))))
        optional = chart([(DAYS[i], seen[i]) for i in range(7)], "Ausgewählte Beiträge je Berliner Wochentag")
    return (section_head("fokus", "01 / LEITARTIKEL", "Im Fokus", label, "focus")
            + lead_content + optional + '</section>')


def row_article(row, ordinal, kind):
    date_label = dt(row.get("published_at"))
    sec = category(row)
    cap = f'<div class="row-index">{ordinal:02d}</div>'
    when = f'<time>{e(date_label)}</time>' if date_label else ""
    marker = f'<div class="row-meta">{when}<span>{e(sec)}</span></div>'
    body = summary(row, 225 if kind == "weekly" else 205)
    text = f'<p>{body}</p>' if body else ""
    return (f'<article class="article-row">{cap}<div>{marker}'
            f'<h3><a href="{href(row["url"])}">{clean(row["title"],153)}</a></h3>{text}</div></article>')


def radar_feature(rows, label):
    categories = Counter(task(row) for row in rows)
    top = rows[0]
    rank = safe_int(top.get("rank"))
    rank_mark = f'<span class="focus-chip">Platz {rank} im Quellfeed</span>' if rank else ""
    feature = f'''<div class="hero-panel radar-feature">{rank_mark}<div class="focus-top"><span>{e(task(top))}</span><span>Hugging Face</span></div>
<h3><a href="{href(top['url'])}">{clean(top['title'],130)}</a></h3><a class="focus-link" href="{href(top['url'])}">Modellkarte öffnen →</a></div>'''
    ranked = sorted(categories.items(), key=lambda p: (-p[1],p[0]))[:5]
    return (section_head("datenbild", "01 / MOMENTAUFNAHME", "Was das Radar erfasst", label, "focus")
            + feature + chart(ranked, "Aufgabenarten in der gedruckten Auswahl")
            + '<p class="micro">Die Aufgabenart folgt dem Modell-Tag. Die Anzeige erhebt keinen Anspruch auf eine Leistungsbewertung.</p></section>')


def radar_card(row):
    rank = safe_int(row.get("rank"))
    rank_label = f"#{rank:02d}" if rank else "—"
    data = []
    for key, label in [("downloads", "Downloads"), ("likes", "Likes")]:
        n = safe_int(row.get(key))
        if n is not None:
            data.append(f'<div><b>{number(n)}</b><span>{label}</span></div>')
    category_label = clean(task(row), 49)
    return ('''<article class="model-card"><div class="model-meta">'''
            f'<b>{rank_label}</b><span>{category_label}</span></div>'
            f'<h3><a href="{href(row["url"])}">{clean(row["title"],112)}</a></h3>'
            '<div class="model-counts">' + "".join(data)
            + f'</div><a class="detail" href="{href(row["url"])}">Modellkarte ↗</a></article>')


def news_feature(rows, label):
    tally = Counter(origin(row) for row in rows)
    top = rows[0]
    top_source = origin(top)
    top_time = clock(top.get("published_at"))
    feature = f'''<div class="hero-panel news-feature"><div class="focus-top"><span>{e(top_source)}</span><time>{e(top_time)}</time></div>
<h3><a href="{href(top['url'])}">{clean(top['title'],180)}</a></h3><a class="focus-link" href="{href(top['url'])}">Schlagzeile an der Quelle öffnen →</a></div>'''
    level = sorted(tally.items(), key=lambda p: (-p[1],p[0]))[:5]
    return (section_head("datenbild", "01 / QUELLENBILD", "Quellen auf einen Blick", label, "focus")
            + feature + chart(level, "Häufigste Feed-Kanäle in dieser Auswahl")
            + '<p class="micro">Diese Verteilung zählt Meldungen im PDF, keine Reichweiten oder Gesamtpublikationen der Medien.</p></section>')


def news_row(row, n):
    stamp = clock(row.get("published_at"))
    domain = urlsplit(safe_url(row.get("url"))).hostname or ""
    return (f'<article class="news-row"><div class="news-marker"><b>{n:02d}</b><time>{e(stamp)}</time></div>'
            f'<div><small>{e(origin(row))}</small><h3><a href="{href(row["url"])}">{clean(row["title"],182)}</a></h3>'
            f'<a class="detail" href="{href(row["url"])}">{clean(domain,60)} ↗</a></div></article>')


def legal(d, kind, issue, title, label):
    source_link = href(d.get("feed_url") or d.get("source_url"))
    source_html = f'<a href="{source_link}">Datenquelle öffnen →</a>' if source_link else ""
    cutoff = dated_clock(d.get("cutoff") or d.get("source_timestamp") or d.get("generated_at"))
    built = dated_clock(d.get("generated_at"))
    source_stamp = dated_clock(d.get("source_generated_at") or d.get("source_timestamp"))
    timestamps = [("Redaktionsschluss", cutoff), ("PDF erstellt", built), ("Quellenstand", source_stamp)]
    timing = "".join(f"<dt>{e(l)}</dt><dd>{e(t)}</dd>" for l,t in timestamps if t)
    return (section_head("impressum", issue, "Impressum und Datenstand", label, "legal")
            + f'''<div class="meta-grid"><div class="legal-card"><h3>Herausgeber und Kontakt</h3>
<address>Philipp Paulik<br>Mozartstraße 1<br>53819 Neunkirchen-Seelscheid<br>Deutschland</address>
<p><a href="mailto:philipp.l.paulik@gmail.com">philipp.l.paulik@gmail.com</a></p>
<p><a href="{U}/impressum/">Online-Impressum</a> · <a href="{U}/datenschutz/">Datenschutz</a></p></div>
<div class="legal-card"><h3>Redaktion und Stand</h3><p>Inhaltlich verantwortlich: Philipp Paulik, Anschrift wie links.</p>
<dl>{timing}</dl></div></div><aside class="notice"><b>Quellen und Einordnung</b><p>{e(EDITION[kind]['method'])}</p>
<p>Titelmotiv: KI-Illustration. Satz, Layout und Logo: Intelligenz Welt. {source_html}</p></aside>{notice_html(d,2)}
<a class="legal-home" href="{U}/berichte/">Weitere Ausgaben bei Intelligenz Welt →</a></section>''')


def render(d):
    kind = d.get("kind")
    if kind not in TITLES:
        raise ValueError("unsupported edition")
    title, issue = TITLES[kind], version(d, kind)
    first, rows = pick(d, kind)
    all_rows = ([first] if first else []) + rows
    period = d.get("period") or {}
    label = plain(period.get("label") or dt(d.get("date_iso") or d.get("generated_at")), 100)
    date_head = dt(d.get("date_iso") or d.get("cutoff") or d.get("generated_at"))
    head = (f'<!doctype html><html lang="de"><head><meta charset="utf-8"><title>{e(title)} · {e(issue)}</title>'
            f'<link rel="stylesheet" href="edition.css"><style>@page{{@top-right{{content:"{e(issue)} / {e(date_head)}"}}}}</style>'
            f'</head><body class="edition-{kind}"><main>')
    # All layouts have discrete pages. Conservative chunk bounds keep even very
    # long fetched titles, German word compounds, and notices within A4.
    step = {"daily": 3, "weekly": 4, "radar": 6, "news": 5}[kind]
    chunks = [rows[x:x+step] for x in range(0,len(rows),step)]
    lens_title = EDITION[kind]["lens"]
    plan = []
    spreads = []
    if first:
        plan += [("fokus", "Im Fokus", lens_title)]
        spreads += [focus(first, all_rows, kind, label, d)]
    elif rows and kind == "radar":
        plan += [("datenbild", lens_title, "Trendplatz und Aufgabenarten")]
        spreads += [radar_feature(rows, label)]
    elif rows and kind == "news":
        plan += [("datenbild", lens_title, "Einstieg und Verteilung")]
        spreads += [news_feature(rows, label)]
    else:
        plan += [("leer", "Keine passenden Einträge", "Verfügbarkeit und Auswahl")]
        spreads += [section_head("leer", title.upper(), "Keine passenden Einträge", label)
                    + '<aside class="notice"><p>Es wurden keine Beiträge aus einem anderen Zeitraum ergänzt.</p></aside></section>']
    for i,chunk in enumerate(chunks, 1):
        ref = f"seite-{i}"
        ss = EDITION[kind]["list"]
        foot = f"Teil {i} von {len(chunks)}"
        nav_l = f"{ss} · {i:02d}" if len(chunks) > 1 else ss
        plan.append((ref, nav_l, foot))
        header = section_head(ref, f"{i+1:02d} / {'DATEN' if kind=='radar' else 'LEKTÜRE'}", ss, foot)
        if kind == "radar":
            inner = '<div class="models">' + "".join(radar_card(x) for x in chunk) + '</div>'
        elif kind == "news":
            inner = '<div class="news-rows">' + "".join(news_row(x,(i-1)*step+j) for j,x in enumerate(chunk,1)) + '</div>'
        else:
            inner = '<div class="articles">' + "".join(row_article(x,(i-1)*step+j+1,kind) for j,x in enumerate(chunk,1)) + '</div>'
        spreads.append(header + inner + '</section>')
    plan.append(("impressum","Impressum und Datenstand","Herausgeber, Methodik und Quelle"))
    count = d.get("counts") or {}
    raw_source_count = safe_int(count.get("in_period")) if isinstance(count, dict) else None
    return (head + cover(kind, title, issue, label, len(all_rows), d.get("fallback") or not all_rows)
            + contents(d, kind, label, all_rows, plan, raw_source_count)
            + "".join(spreads) + legal(d, kind, issue, title, label) + '</main></body></html>')


def generate(source,dest,cli,browser,assets=None):
    raw=source.read_bytes()
    if len(raw)>1_500_000:raise ValueError('snapshot too large')
    d=json.loads(raw)
    html_text=render(d)
    dest.parent.mkdir(parents=True,exist_ok=True)
    assets=Path(assets) if assets else ROOT/'assets'
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        stage=Path(tmp)
        for f in ('edition.css','iw-logo-margin.svg','iw-logo.svg','iw-concepts.jpg'):
            shutil.copyfile(assets/f,stage/f)
        (stage/'index.html').write_text(html_text,encoding='utf-8')
        path=stage/'final.pdf'
        proc=subprocess.run([cli,'build','index.html','--executable-browser',browser,'--timeout','45','-o',str(path)],cwd=stage,capture_output=True,text=True,timeout=100)
        if proc.returncode or not path.is_file() or path.stat().st_size>4_000_000:
            raise RuntimeError('PDF build failed or exceeded size: '+proc.stderr[-1800:])
        os.replace(path,dest)
    return dest


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('snapshot',type=Path);p.add_argument('pdf',type=Path)
    p.add_argument('--cli',default='vivliostyle');p.add_argument('--browser',default='chromium')
    a=p.parse_args()
    print(generate(a.snapshot,a.pdf,a.cli,a.browser))
