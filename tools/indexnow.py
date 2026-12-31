"""Submit newly published or materially updated IW pages after Pages deployment."""
import argparse
from datetime import datetime, timezone
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import subprocess
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

HOST = 'intelligenz-welt.de'
BASE = 'https://' + HOST
ENDPOINT = 'https://api.indexnow.org/indexnow'
# Migrate the recent retry window once, not the entire existing archive.
START = datetime(2026, 12, 14, tzinfo=timezone.utc)
ROUTE = re.compile(r'/(artikel|en/articles)/([a-z0-9][a-z0-9-]*)/')
KEY = re.compile(r'[a-zA-Z0-9-]{8,128}')
NS = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
STATE = Path('data/indexnow-state.json')
# Core pages are not articles, so they carry no sitemap revision. They are
# submitted once per CORE_REVISION instead of on every deploy: their HTML
# changes constantly (article lists, radar counters), so a content hash
# would fire on nearly every build. Bump CORE_REVISION after a redesign or
# another material change to resubmit them exactly once.
CORE_REVISION = '2026-12-29T16:24:00+01:00'
CORE_PAGES = {
    BASE + '/': 'index.html',
    BASE + '/en/': 'en/index.html',
    BASE + '/en/newsletter/': 'en/newsletter/index.html',
}


class Head(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonicals = []
        self.noindex = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'link' and 'canonical' in (attrs.get('rel') or '').lower().split():
            self.canonicals.append(attrs.get('href'))
        if tag == 'meta' and (attrs.get('name') or '').lower() in {'robots', 'bingbot'}:
            directives = re.split(r'[,\s]+', (attrs.get('content') or '').lower())
            self.noindex |= bool({'noindex', 'none'}.intersection(directives))


def route(url):
    parsed = urlsplit(url)
    match = ROUTE.fullmatch(parsed.path)
    if parsed.scheme != 'https' or parsed.netloc != HOST or parsed.query or parsed.fragment or not match:
        raise ValueError('Not a canonical IW article URL')
    prefix, slug = match.groups()
    return slug if prefix == 'artikel' else 'en/articles/' + slug


def identifier(url):
    if url in CORE_PAGES:
        return 'core:' + urlsplit(url).path
    return route(url)


def stamp(value):
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        raise ValueError('IndexNow article date needs a timezone')
    return dt


def read_state(path=STATE):
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding='utf-8'))


def candidates(out, state, now=None):
    now = now or datetime.now(timezone.utc)
    result = {}
    for sitemap in ('sitemap.xml', 'en/sitemap.xml', 'es/sitemap.xml', 'nl/sitemap.xml'):
        source = out / sitemap
        if not source.is_file():
            continue
        for row in ET.parse(source).getroot().findall(NS + 'url'):
            url = row.findtext(NS + 'loc', '')
            try:
                ident = route(url)
                rev = row.findtext(NS + 'lastmod', '')
                dt = stamp(rev)
            except ValueError:
                continue
            if dt > now or (ident not in state and dt < START):
                continue
            previous = state.get(ident)
            if previous and stamp(previous) >= dt:
                continue
            file = out / urlsplit(url).path.strip('/') / 'index.html'
            if not file.is_file():
                continue
            head = Head()
            head.feed(file.read_text(encoding='utf-8').partition('</head>')[0])
            if not head.noindex and head.canonicals == [url]:
                result[url] = rev
    for url, relative in CORE_PAGES.items():
        previous = state.get(identifier(url))
        if previous and stamp(previous) >= stamp(CORE_REVISION):
            continue
        file = out / relative
        if not file.is_file():
            continue
        head = Head()
        head.feed(file.read_text(encoding='utf-8').partition('</head>')[0])
        if not head.noindex and head.canonicals == [url]:
            result[url] = CORE_REVISION
    return dict(sorted(result.items()))


def build(out, manifest, key):
    if key and not KEY.fullmatch(key):
        print('::warning::IndexNow: ungültiges Key-Format; Website wird ohne Meldungen veröffentlicht.')
        key = ''
    if key:
        (out / (key + '.txt')).write_text(key + '\n', encoding='utf-8')
    pending = candidates(out, read_state()) if key else {}
    manifest.write_text(json.dumps(pending, ensure_ascii=False) + '\n', encoding='utf-8')
    print(f'IndexNow: {len(pending)} URLs im Deployment-Artefakt')


def send(pending, key, open_url=urlopen, sleep=time.sleep):
    for url, revision in pending.items():
        identifier(url)
        stamp(revision)
    if not pending or not key:
        print('IndexNow: keine Meldung nötig (keine URLs oder kein Key).')
        return {}
    if not KEY.fullmatch(key):
        raise ValueError('Invalid INDEXNOW_KEY format')
    location = f'{BASE}/{key}.txt'
    for attempt in range(6):
        try:
            q = Request(location, headers={'Cache-Control': 'no-cache'})
            with open_url(q, timeout=15) as response:
                if response.status == 200 and response.geturl() == location and response.read(256).decode().strip() == key:
                    break
        except (URLError, TimeoutError, UnicodeError):
            pass
        if attempt < 5:
            sleep(20)
    else:
        print('::warning::IndexNow: Key-Datei noch nicht bestätigt; erneuter Versuch im nächsten Build.')
        return {}
    urls = sorted(pending)
    accepted = {}
    for pos in range(0, len(urls), 10_000):
        batch = urls[pos:pos + 10_000]
        payload = {'host': HOST, 'key': key, 'keyLocation': location, 'urlList': batch}
        request = Request(ENDPOINT, data=json.dumps(payload).encode('utf-8'),
                          headers={'Content-Type': 'application/json; charset=utf-8'})
        try:
            with open_url(request, timeout=30) as response:
                status = response.status
        except HTTPError as exc:
            status = exc.code
        except (URLError, TimeoutError):
            status = None
        if status not in (200, 202):
            print(f'::warning::IndexNow: HTTP {status or "nicht erreichbar"}; nicht bestätigte URLs bleiben offen.')
            break
        accepted.update((url, pending[url]) for url in batch)
        print(f'IndexNow: HTTP {status}, {len(batch)} URLs angenommen (keine Indexierungsgarantie).')
    return accepted


def merge_acknowledgements(state, accepted):
    merged = dict(state)
    for url, rev in accepted.items():
        name = identifier(url)
        old = merged.get(name)
        if not old or stamp(old) < stamp(rev):
            merged[name] = rev
    return merged


def persist(accepted):
    if not accepted:
        return
    def git(*args, check=True):
        return subprocess.run(['git', *args], check=check)
    for _ in range(3):
        git('fetch', 'origin', 'main')
        git('checkout', '--detach', 'FETCH_HEAD')
        before = read_state()
        after = merge_acknowledgements(before, accepted)
        if before == after:
            return
        STATE.write_text(json.dumps(after, indent=1, sort_keys=True) + '\n', encoding='utf-8')
        git('add', str(STATE))
        git('-c', 'user.name=site-bot', '-c', 'user.email=bot@users.noreply.github.com',
            'commit', '-m', 'IndexNow: gemeldete URLs vermerkt')
        if git('push', 'origin', 'HEAD:refs/heads/main', check=False).returncode == 0:
            return
    raise RuntimeError('IndexNow: akzeptierte URLs konnten nicht gespeichert werden; nächster Build versucht es erneut')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    b = commands.add_parser('build')
    b.add_argument('out', type=Path)
    b.add_argument('manifest', type=Path)
    s = commands.add_parser('submit')
    s.add_argument('manifest', type=Path)
    args = parser.parse_args()
    key = os.environ.get('INDEXNOW_KEY', '').strip()
    if args.command == 'build':
        build(args.out, args.manifest, key)
    else:
        persist(send(json.loads(args.manifest.read_text(encoding='utf-8')), key))


if __name__ == '__main__':
    main()
