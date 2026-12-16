"""Generate public IW radar, news and weekly PDFs in an already-built site.

This is a post-build staging step, not a web server, uploader or scheduler.
The existing daily lead-wall and weekly newsletter pipeline is never modified.
Place this module alongside render_edition.py, daily_weekly.py and radar_news.py,
or set --engine-dir for a local development copy.
"""
from __future__ import annotations

import argparse
from datetime import datetime, time, timedelta, timezone
import hashlib
from html import escape
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.error import URLError
from zoneinfo import ZoneInfo

BERLIN = ZoneInfo('Europe/Berlin')
SITE = 'https://intelligenz-welt.de'
MAX_RADAR_AGE = timedelta(hours=6)
MAX_PDF_BYTES = 4_000_000
SLUGS = {'radar': 'modell-radar', 'news': 'ki-news', 'weekly': 'wochenausgabe'}
NAMES = {'radar': 'Modell-Radar', 'news': 'KI-News', 'weekly': 'Wochenausgabe'}
W_EXAMPLES = ('/modelle/', '/news/', '/berichte/')

CSS = """
:root{color:#10213a;background:#f7f9fc;font:16px/1.6 system-ui,-apple-system,'Segoe UI',sans-serif;--blue:#1d6bc0}
*{box-sizing:border-box}body{margin:0}.wrap{max-width:1130px;padding-inline:clamp(16px,4vw,36px);margin:auto}a{color:#124f90}
header{background:#fff;border-bottom:1px solid #dfe7ef}header .wrap{min-height:64px;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;padding-block:10px}
.brand{font-weight:780;display:flex;align-items:center;gap:8px;color:#10213a;text-decoration:none}.brand img{display:block;width:30px;height:30px}main{padding-block:clamp(28px,6vw,72px)}
h1{font-size:clamp(42px,8vw,86px);line-height:1;letter-spacing:-.055em;margin:0}h2{font-size:clamp(24px,3vw,34px);line-height:1.13;margin:0;letter-spacing:-.035em}
.lead{max-width:68ch;color:#37516f;margin:18px 0 32px}.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}
.card{min-width:0;background:#fff;border-radius:20px;overflow:hidden;border:1px solid #e1e9f1;display:flex;flex-direction:column}
figure{margin:0;background:#e7f2ff;display:grid;place-items:center;aspect-ratio:4/3;min-height:140px;padding:14px;overflow:hidden}
figure img{display:block;max-height:230px;max-width:100%;width:auto;height:auto;object-fit:contain;box-shadow:0 6px 17px #10213a26}
.copy{display:flex;flex-direction:column;align-items:flex-start;flex:1;padding:20px;gap:9px}.copy p{margin:0}.copy small{color:#385675}.copy .buttons{margin-top:auto;display:flex;gap:12px;flex-wrap:wrap;align-items:center;padding-top:13px}
.primary{display:inline-flex;min-height:44px;align-items:center;background:var(--blue);color:#fff;text-decoration:none;font-weight:700;padding:8px 14px;border-radius:9px}.details{margin-top:24px;padding:20px;border-radius:14px;background:#e9f3ff}
footer{padding-block:24px;border-top:1px solid #dfe7ef}.footlinks{display:flex;flex-wrap:wrap;gap:16px}a:focus-visible{outline:3px solid #0b315d;outline-offset:3px}
@media(max-width:850px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:550px){.grid{grid-template-columns:minmax(0,1fr)}}
"""


def basic_object(path: Path, limit: int):
    with path.open('rb') as f:
        raw = f.read(limit + 1)
    if len(raw) > limit:
        raise ValueError(f'Input too large: {path.name}')
    return json.loads(raw)


def offline_radar(path, proof, parse_time):
    meta = basic_object(proof, 4096)
    if not isinstance(meta, dict) or set(meta) != {'captured_at', 'sha256'}:
        raise ValueError('Radar proof needs captured_at and sha256')
    with path.open('rb') as f:
        data = f.read(2_000_001)
    if len(data) > 2_000_000 or hashlib.sha256(data).hexdigest() != meta['sha256']:
        raise ValueError('Radar proof hash does not match the bounded input')
    rows = json.loads(data)
    if not isinstance(rows, list):
        raise ValueError('Radar source must be a JSON list')
    return rows, parse_time(meta['captured_at'])


def date_label(a):
    return a.astimezone(BERLIN).strftime('%d.%m.%Y um %H:%M Uhr (Berlin)')


def build_payloads(out, cutoff, radar_input, rn, dw):
    berlin = cutoff.astimezone(BERLIN)
    day = berlin.date()
    window = (
        datetime.combine(day, time.min, tzinfo=BERLIN),
        datetime.combine(day + timedelta(days=1), time.min, tzinfo=BERLIN),
    )
    files = {}
    warn = {}
    for kind in ('radar', 'news'):
        try:
            if kind == 'radar':
                if radar_input is None:
                    raise ValueError('Radar-Erfassung fehlt.')
                rows, stamp = radar_input
                if cutoff - stamp > MAX_RADAR_AGE:
                    raise ValueError('Radar-Erfassung älter als sechs Stunden.')
                data = rn.normalize_radar(rows, period=window, cutoff=cutoff, captured_at=stamp, generated_at=berlin, limit=19)
            else:
                rows = rn.bounded_json(out / 'news.json', max_bytes=2_000_000)
                data = rn.normalize_news(rows, period=window, cutoff=cutoff, generated_at=berlin, limit=13)
            if data['status'] != 'ok' or not data['entries']:
                raise ValueError('Keine geeigneten Daten im heutigen Ausgabenfenster.')
            data.update({
                'issue_id': 'IW-' + ('MR' if kind == 'radar' else 'NEWS') + '-' + day.strftime('%Y%m%d'),
                'period': {'label': berlin.strftime('%d.%m.%Y')},
                'cutoff': berlin.isoformat(timespec='seconds'),
            })
            if kind == 'radar':
                data['notices'] = [
                    data['description'], 'Snapshot vom ' + date_label(stamp) + '. Die ursprünglichen Trendplätze bleiben erhalten.',
                ]
            else:
                data['notices'] = [
                    data['description'],
                    'Tagesauswahl bis ' + date_label(cutoff) + '. Neueste berücksichtigte Meldung: ' + date_label(rn.parse_time(data['source_timestamp'])) + '.',
                ]
            files[kind] = data
        except (OSError, ValueError, OverflowError) as exc:
            warn[kind] = str(exc)
    try:
        # Fixed path: no remote fetch, no fallback to another editorial source.
        rows, status, digest = dw.prepare_source(str(out / 'api/v1/articles.json'), None, False)
        data = dw.edition('weekly', cutoff, None, None, rows, status, digest, 9)
        if not (data.get('lead') or data.get('articles')):
            raise ValueError('Keine belegten Artikel für die letzte abgeschlossene Woche.')
        files['weekly'] = data
    except (OSError, ValueError, OverflowError) as exc:
        warn['weekly'] = str(exc)
    return files, warn


def valid_pdf(path):
    if not path.is_file() or not 1_000 <= path.stat().st_size <= MAX_PDF_BYTES:
        return False
    with path.open('rb') as f:
        if f.read(5) != b'%PDF-':
            return False
        return b'%%EOF' in f.read()[-2048:]


def first_page(pdf, image, pdftoppm):
    """Render the cover independently of the already-approved public PDF."""
    subprocess.run(
        [pdftoppm, '-f', '1', '-l', '1', '-scale-to', '960', '-singlefile',
         '-jpeg', '-jpegopt', 'quality=86', str(pdf), str(image.with_suffix(''))],
        cwd=pdf.parent, capture_output=True, check=True, timeout=30,
    )
    if not image.is_file() or not 500 <= image.stat().st_size <= 800_000:
        raise RuntimeError('Kein gültiges Titelfoto.')
    with image.open('rb') as f:
        if f.read(3) != b'\xff\xd8\xff':
            raise RuntimeError('Vorschau ist kein JPEG.')


def atomic_write(path, data):
    if path.exists() and path.read_bytes() == data:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        f = Path(temp.name)
        try:
            temp.write(data)
            temp.flush()
            f.chmod(0o644)
            f.replace(path)
        finally:
            f.unlink(missing_ok=True)


def cta(path, heading, href, text):
    """Add or refresh one owned CTA. Nothing else in the HTML is serialized."""
    if not path.is_file():
        return False
    original = path.read_text(encoding='utf-8')
    owned = re.compile(r'<p class="iw-print-cta" data-iw-public-editions="1">[^<]*<a class="btn" href="[^"]+">[^<]+</a></p>')
    html = owned.sub('', original)
    match = re.search(heading, html)
    if not match:
        return False
    insert = f'<p class="iw-print-cta" data-iw-public-editions="1"><a class="btn" href="{escape(href, quote=True)}">{escape(text)}</a></p>'
    html = html[:match.end()] + insert + html[match.end():]
    atomic_write(path, html.encode('utf-8'))
    return True


def cards_page(results):
    cards = []
    summaries = {
        'radar': 'Die Trends aus dem Modell-Radar als kompakte Ausgabe. Likes und Downloads sind keine Qualitätsbewertung.',
        'news': 'Ausgewählte Schlagzeilen aus dem KI-Pulse mit Datum und Link zur Originalquelle.',
        'weekly': 'Ausgewählte redaktionelle Beiträge aus der letzten abgeschlossenen Kalenderwoche.',
    }
    for kind in ('radar', 'news', 'weekly'):
        result = results.get(kind, {})
        label = result.get('label', '')
        cover = result.get('cover')
        pdf = result.get('pdf')
        if cover:
            visual = f'<figure><img src="{escape(cover, quote=True)}" alt="Titelblatt: {NAMES[kind]}, {escape(label, quote=True)}" loading="lazy"></figure>'
        else:
            visual = '<figure aria-hidden="true">Intelligenz Welt</figure>'
        if pdf:
            buttons = f'<a class="primary" href="{escape(pdf, quote=True)}">PDF öffnen</a>'
        elif kind == 'weekly':
            buttons = f'<a class="primary" href="{escape(cover, quote=True)}">Titelblatt ansehen</a>' if cover else '<span>Derzeit keine Vorschau verfügbar</span>'
        else:
            buttons = '<span>Derzeit keine aktuelle PDF-Ausgabe verfügbar</span>'
        if kind in ('radar','news'):
            buttons += f' <a href="{"/modelle/" if kind == "radar" else "/news/"}">Online lesen</a>'
        status = 'Öffentliche PDF-Ausgabe' if label else ''
        meta = f'<small>{escape(label)} · {escape(status)}</small>' if label else ''
        cards.append(f'<article class="card" id="{SLUGS[kind]}">{visual}<div class="copy"><h2>{NAMES[kind]}</h2>{meta}<p>{summaries[kind]}</p><div class="buttons">{buttons}</div></div></article>')
    return f'''<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ausgaben als PDF | Intelligenz Welt</title><link rel="canonical" href="{SITE}/ausgaben/">
<meta name="description" content="Modell-Radar und KI-News als aktuelle PDF-Ausgaben. Außerdem die redaktionelle Wochenausgabe als freies PDF.">
<style>{CSS}</style></head>
<body><header><div class="wrap"><a class="brand" href="/"><img src="/assets/branding/logo.svg" alt=""> Intelligenz Welt</a><a href="/berichte/">Tagesausgabe</a></div></header>
<main class="wrap"><h1>Ausgaben</h1><p class="lead">Modell-Radar, KI-News und die Wochenausgabe zum Nachlesen und Ausdrucken. Die öffentliche Ausgabe zeigt den Stand zum jeweiligen Redaktionsschluss.</p>
<div class="grid">{''.join(cards)}</div>
<aside class="details"><h2>Tagesausgabe</h2><p>Die bestehende Tagesausgabe findest du weiterhin unter Berichte. Für den PDF-Zugang gilt dort die gewohnte Bestätigung per E-Mail.</p><a href="/berichte/">Zu den Berichten</a> · <a href="/archiv/">Ältere Ausgaben im Archiv</a></aside></main>
<footer><div class="wrap footlinks"><a href="/">Startseite</a><a href="/impressum/">Impressum</a><a href="/datenschutz/">Datenschutz</a></div></footer></body></html>'''


def stage_publish(out, workbase, data, args, engine):
    result = {}
    staged = {}
    with tempfile.TemporaryDirectory(prefix='edition-public-', dir=workbase) as tmp:
        temp = Path(tmp)
        for kind, snapshot in data.items():
            src = temp / (kind + '.json')
            src.write_text(json.dumps(snapshot, ensure_ascii=False, allow_nan=False), encoding='utf-8')
            pdf = temp / (kind + '.pdf')
            cover = temp / (kind + '.jpg')
            try:
                engine.generate(src, pdf, args.cli, args.browser)
                if not valid_pdf(pdf):
                    raise RuntimeError('Renderer output did not pass PDF bounds checks')
                # Paths are constructed from our issue labels, never from untrusted feed rows.
                issue = snapshot['issue_id']
                if not re.fullmatch(r'IW-(?:(?:MR|NEWS)-[0-9]{8}|W-[0-9]{4}-KW[0-9]{2})', issue):
                    raise RuntimeError('Invalid generated issue ID')
                row = {'label': snapshot['period']['label']}
                if kind in ('radar', 'news', 'weekly'):
                    rel = f'ausgaben/datei/{issue}.pdf'
                    staged[rel] = pdf.read_bytes()
                    row['pdf'] = '/' + rel
                try:
                    first_page(pdf, cover, args.pdftoppm)
                    rel = f'ausgaben/vorschau/{issue}.jpg'
                    staged[rel] = cover.read_bytes()
                    row['cover'] = '/' + rel
                except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
                    print(f'Vorschau {kind} ausgelassen: {exc}', file=sys.stderr)
                if row.get('pdf') or row.get('cover'):
                    result[kind] = row
            except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
                print(f'Ausgabe {kind} ausgelassen: {exc}', file=sys.stderr)
    for rel, content in staged.items():
        atomic_write(out / rel, content)
    return result


def cli(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--site-out', type=Path, required=True)
    p.add_argument('--engine-dir', type=Path, default=Path(__file__).resolve().parent)
    p.add_argument('--work-dir', type=Path)
    p.add_argument('--cli', default='vivliostyle')
    p.add_argument('--browser', default='chromium')
    p.add_argument('--pdftoppm', default='pdftoppm')
    p.add_argument('--no-network', action='store_true')
    p.add_argument('--radar-file', type=Path)
    p.add_argument('--radar-proof', type=Path)
    p.add_argument('--as-of', help='ISO-Zeitpunkt mit Offset/Z für reproduzierbare lokale Prüfung')
    a = p.parse_args(argv)
    if bool(a.radar_file) != bool(a.radar_proof):
        p.error('--radar-file und --radar-proof müssen gemeinsam gesetzt werden')
    try:
        out = a.site_out.resolve(strict=True)
        if not out.is_dir() or not any((out / slug / 'index.html').is_file() for slug in ('news', 'modelle')):
            raise ValueError('--site-out muss ein gebautes IW-Site-Verzeichnis sein.')
        engine_dir = a.engine_dir.resolve(strict=True)
        sys.path.insert(0, str(engine_dir))
        import daily_weekly as dw
        import radar_news as rn
        import render_edition as engine
        for opt in ('cli', 'browser'):
            cmd = getattr(a, opt)
            exe = shutil.which(cmd)
            if not exe:
                raise ValueError(f'Ausgaben-Renderer fehlt: {cmd}')
            setattr(a, opt, str(Path(exe).resolve()))
        work = (a.work_dir or out.parent / '.iw-print-build').resolve()
        if work.is_relative_to(out):
            raise ValueError('Privater Renderer-Ordner darf nicht in der öffentlichen Site liegen.')
        work.mkdir(parents=True, exist_ok=True)
        cutoff = rn.parse_time(a.as_of) if a.as_of else None
        radar = None
        try:
            if a.radar_file:
                radar = offline_radar(a.radar_file, a.radar_proof, rn.parse_time)
            elif not a.no_network and not cutoff:
                radar = rn.fetch_public('radar')
        except (OSError, ValueError, URLError) as exc:
            print(f'Radarquelle nicht verfügbar: {exc}', file=sys.stderr)
        cutoff = cutoff or datetime.now(timezone.utc)
        data, warnings = build_payloads(out, cutoff, radar, rn, dw)
        for k, why in warnings.items():
            print(f'Ausgabe {k} ausgelassen: {why}', file=sys.stderr)
        result = stage_publish(out, work, data, a, engine)
        atomic_write(out / 'ausgaben/index.html', cards_page(result).encode('utf-8'))
        specs = [
            ('modelle', r'<h1>Modell-Radar</h1>', '/ausgaben/#modell-radar', 'Modell-Radar als PDF'),
            ('news', r'<h1>KI-News</h1>', '/ausgaben/#ki-news', 'KI-News als PDF'),
            ('berichte', r'<h1>[^<>]+</h1>', '/ausgaben/', 'Weitere Ausgaben'),
        ]
        for slug, heading, href, label in specs:
            if not cta(out / slug / 'index.html', heading, href, label):
                print(f'Ausgaben-Link nicht eingesetzt: /{slug}/', file=sys.stderr)
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    except (OSError, ValueError, OverflowError) as exc:
        print(f'Ausgaben-Staging abgebrochen: {exc}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(cli())
