"""IW add-on edition inputs, using only existing IW or Hugging Face data.

Pure normalizers do not fetch. A radar publication must have a proven capture
timestamp from the source retrieval (not the PDF build time or file mtime).
News uses each original feed's publication timestamp. Cutoffs and all supplied
times must be timezone aware; edition intervals are [start, end).
Optional live fetching is bounded and limited to the exact approved feed URLs.
"""
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit
from urllib.request import build_opener, HTTPRedirectHandler, Request
import ipaddress
import json
import re
import time

HF_FEED = 'https://huggingface.co/api/models?sort=trendingScore&limit=20'
IW_NEWS_FEED = 'https://intelligenz-welt.de/news.json'
MAX_BYTES = 2 * 1024 * 1024
MAX_LOCAL_BYTES = 16 * 1024 * 1024
MAX_MODEL_ROWS = 20
MAX_NEWS_ROWS = 300
MEDIA = frozenset({
    'THE DECODER', 'The Verge AI', 'TechCrunch AI',
    'Hugging Face Blog', 'Hacker News', 'heise online',
})
REPO = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,95}/[A-Za-z0-9][A-Za-z0-9_.-]{0,95}\Z')
RISK = re.compile(r'uncensored|nsfw|abliterat', re.I)
DOMAIN = re.compile(r'^(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$', re.I)
PRIVATE_SUFFIX = ('.local', '.localhost', '.internal', '.test', '.lan', '.home', '.invalid')
METADATA = {
    'radar': (
        'Modell-Radar',
        'Trending-Auswahl aus der öffentlichen Hugging-Face-API. Likes und Downloads sind keine Qualitäts- oder Leistungsbewertung.',
        'https://intelligenz-welt.de/modelle/',
        HF_FEED,
    ),
    'news': (
        'KI-News',
        'Ausgewählte Schlagzeilen aus den bestehenden KI-Pulse-Feeds. Titel mit Originalquelle, kein Nachdruck von Artikeln oder Anrisstexten.',
        'https://intelligenz-welt.de/news/',
        IW_NEWS_FEED,
    ),
}


class InputError(ValueError):
    """Invalid or unavailable edition input."""


def parse_time(value):
    """Validate an explicit timezone-aware ISO timestamp/datetime."""
    if isinstance(value, str):
        try:
            value = datetime.fromisoformat(value.replace('Z', '+00:00') if value.endswith('Z') else value)
        except ValueError as exc:
            raise InputError('Invalid ISO timestamp') from exc
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise InputError('A timezone-aware timestamp is required')
    return value.astimezone(timezone.utc)


def feed_time(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    # IW stores publication timestamps in Unix seconds, not milliseconds.
    if not 0 < value <= 4102444800:
        return None
    try:
        return datetime.fromtimestamp(value, tz=timezone.utc)
    except (ValueError, OverflowError, OSError):
        return None


def bounded_json(path, max_bytes=MAX_LOCAL_BYTES):
    """Read an explicitly selected local build input; this performs no I/O beyond that file."""
    with Path(path).open('rb') as f:
        data = f.read(max_bytes + 1)
    return decode_list(data, max_bytes)


def decode_list(data, max_bytes):
    if len(data) > max_bytes:
        raise InputError('Edition input exceeds the byte limit')
    try:
        value = json.loads(data)
    except (ValueError, TypeError, RecursionError) as exc:
        raise InputError('Edition input is not valid JSON') from exc
    if not isinstance(value, list):
        raise InputError('Edition feed must be a JSON list')
    return value


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise InputError('An edition input redirect was rejected')


def fetch_public(kind):
    """Fetch only one exact HTTPS endpoint; never fetch URLs from story content."""
    url = {'radar': HF_FEED, 'news': IW_NEWS_FEED}.get(kind)
    if not url:
        raise InputError('Unknown edition feed')
    opener = build_opener(NoRedirect)
    request = Request(url, headers={'Accept': 'application/json', 'User-Agent': 'Intelligenz-Welt-Druckausgaben/1.0'})
    deadline = time.monotonic() + 12
    with opener.open(request, timeout=6) as response:
        if response.geturl() != url or response.headers.get_content_type() != 'application/json':
            raise InputError('Unexpected edition source or content type')
        chunks = []
        size = 0
        while True:
            if time.monotonic() > deadline:
                raise InputError('Edition source exceeded the time limit')
            # read1 returns buffered data after at most one network read.
            chunk = response.read1(min(65536, MAX_BYTES + 1 - size))
            if not chunk:
                break
            chunks.append(chunk)
            size += len(chunk)
            if size > MAX_BYTES:
                raise InputError('Edition input exceeds the byte limit')
    return decode_list(b''.join(chunks), MAX_BYTES), datetime.now(timezone.utc)


def envelope(kind, generated_at, status, entries=(), timestamp=None, timestamp_kind=None):
    title, description, source_url, feed_url = METADATA[kind]
    return {
        'kind': kind,
        'title': title,
        'description': description,
        'generated_at': parse_time(generated_at or datetime.now(timezone.utc)).isoformat(),
        'status': status,
        'source_url': source_url,
        'feed_url': feed_url,
        'source_timestamp': timestamp.isoformat() if timestamp else None,
        'source_timestamp_kind': timestamp_kind,
        'entries': list(entries),
    }


def window(period, cutoff):
    start, end = map(parse_time, period)
    if start >= end:
        raise InputError('Edition start must precede edition end')
    return start, end, parse_time(cutoff)


def nonnegative_int(value):
    return value if type(value) is int and 0 <= value <= 10**12 else None


def plain(value, limit):
    if not isinstance(value, str):
        return None
    s = ' '.join(value.split())
    if not s or len(s) > limit or any(ord(c) < 32 or ord(c) == 127 for c in s):
        return None
    return s


def normalize_radar(models, *, period, cutoff, captured_at, generated_at=None, limit=20):
    """Normalize HF API and existing IW data/models.json rows (sorted order is upstream)."""
    start, end, cut = window(period, cutoff)
    if captured_at is None:
        return envelope('radar', generated_at, 'capture_unknown')
    captured = parse_time(captured_at)
    if not start <= captured < end or captured > cut:
        return envelope('radar', generated_at, 'outside_edition', timestamp=captured, timestamp_kind='captured_at')
    if not isinstance(models, list):
        raise InputError('Radar must be a JSON list')
    seen = set()
    entries = []
    for rank, row in enumerate(models[:MAX_MODEL_ROWS], start=1):
        if not isinstance(row, dict):
            continue
        model = row.get('id')
        if not isinstance(model, str) or not REPO.fullmatch(model) or RISK.search(model) or model.lower() in seen:
            continue
        seen.add(model.lower())
        # Construct safe repository links; do not copy source-provided URLs.
        data = {'title': model, 'url': 'https://huggingface.co/' + model, 'source': 'Hugging Face', 'rank': rank}
        tag = plain(row.get('pipeline_tag', row.get('tag')), 50)
        if tag:
            data['pipeline_tag'] = tag
        for field, raw in (
            ('likes', row.get('likes')),
            ('downloads', row.get('downloads', row.get('dl'))),
            ('trend_score', row.get('trendingScore')),
        ):
            value = nonnegative_int(raw)
            if value is not None:
                data[field] = value
        entries.append(data)
    entries = entries[:max(0, min(limit, MAX_MODEL_ROWS))]
    return envelope('radar', generated_at, 'ok' if entries else 'empty', entries, captured, 'captured_at')


def public_story_url(value):
    if not isinstance(value, str) or len(value) > 2048 or any(ord(ch) < 33 or ord(ch) == 127 or ch == '\\' for ch in value):
        return None
    try:
        p = urlsplit(value)
        host = p.hostname
        if p.scheme != 'https' or p.username or p.password or p.port not in (None, 443) or not host:
            return None
    except ValueError:
        return None
    # This URL will be a link in the PDF, not a network request from the renderer.
    try:
        ipaddress.ip_address(host)
    except ValueError:
        pass
    else:
        return None
    if not DOMAIN.fullmatch(host) or host.endswith(PRIVATE_SUFFIX):
        return None
    return urlunsplit(('https', host.lower(), p.path or '/', p.query, ''))


def normalize_news(rows, *, period, cutoff, generated_at=None, limit=32):
    """Normalize dated headlines from IW news.json / data/ai_archive.json."""
    start, end, cut = window(period, cutoff)
    if not isinstance(rows, list):
        raise InputError('News must be a JSON list')
    eligible = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        title = plain(row.get('title'), 260)
        url = public_story_url(row.get('url'))
        source = plain(row.get('src'), 80)
        published = feed_time(row.get('ts'))
        if not title or not url or source not in MEDIA or not published or not start <= published < end or published > cut:
            continue
        eligible.append((published, title, source, url))
    # Preserve stable input order among equal times, while eliminating repeated links.
    eligible.sort(key=lambda row: row[0], reverse=True)
    entries, seen = [], set()
    for published, title, source, url in eligible:
        if url in seen:
            continue
        seen.add(url)
        entries.append({'title': title, 'url': url, 'source': source, 'published_at': published.isoformat()})
        if len(entries) >= MAX_NEWS_ROWS:
            break
    entries = entries[:max(0, min(limit, MAX_NEWS_ROWS))]
    newest = eligible[0][0] if eligible else None
    return envelope('news', generated_at, 'ok' if entries else 'empty', entries, newest, 'latest_publication' if newest else None)


def write_snapshot(path, payload):
    """Write cache-ready JSON atomically inside a caller-chosen local directory."""
    import os
    from tempfile import NamedTemporaryFile
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode='w', encoding='utf-8', dir=target.parent, delete=False) as f:
        tmp = Path(f.name)
        try:
            json.dump(payload, f, ensure_ascii=False, separators=(',', ':'), allow_nan=False)
            f.write('\n')
        except Exception:
            tmp.unlink(missing_ok=True)
            raise
    try:
        os.replace(tmp, target)
    finally:
        tmp.unlink(missing_ok=True)
