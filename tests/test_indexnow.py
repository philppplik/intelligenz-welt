from datetime import datetime, timezone
from io import BytesIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from urllib.error import HTTPError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import indexnow as m

DE = m.BASE + '/artikel/beispiel/'
EN = m.BASE + '/en/articles/example/'
REV = '2026-12-16T08:00:00+01:00'
NEW = '2026-12-17T08:00:00+01:00'
KEY = 'local-fake-key-123'


class Response(BytesIO):
    def __init__(self, value, status, url):
        super().__init__(value)
        self.status, self.url = status, url

    def geturl(self):
        return self.url


class IndexNowTest(unittest.TestCase):
    def test_only_canonical_published_de_and_en_articles_are_exported(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp)
            for url, meta in [(DE, ''), (EN, ''), (m.BASE+'/artikel/privat/', '<meta name="robots" content="noindex,follow">'), (m.BASE+'/artikel/alt/', ''), (m.BASE+'/artikel/alias/', ''), (m.BASE+'/artikel/zukunft/', '')]:
                path = out / url.removeprefix(m.BASE).strip('/') / 'index.html'
                path.parent.mkdir(parents=True)
                canonical = DE if '/alias/' in url else url
                path.write_text(f'<head><link rel="canonical" href="{canonical}">{meta}</head>', encoding='utf-8')
            for name, rows in [
                ('sitemap.xml', [(DE, REV), (m.BASE+'/artikel/privat/', REV), (m.BASE+'/artikel/alt/', '2026-10-25T10:00:00Z'), (m.BASE+'/artikel/zukunft/', NEW), (m.BASE+'/artikel/alias/', REV), (m.BASE+'/kontakt/', REV)]),
                ('en/sitemap.xml', [(EN, REV)])]:
                path = out / name
                path.parent.mkdir(exist_ok=True)
                path.write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{u}</loc><lastmod>{r}</lastmod></url>' for u,r in rows)+'</urlset>', encoding='utf-8')
            now = datetime(2026,12,16,12,tzinfo=timezone.utc)
            self.assertEqual(m.candidates(out, {}, now), {DE: REV, EN: REV})
            self.assertEqual(m.candidates(out, {'beispiel': REV}, now), {EN: REV})
            self.assertEqual(m.candidates(out, {}, datetime(2027,1,1,tzinfo=timezone.utc))[DE], REV)

    def test_acceptance_preserves_exact_deployed_revision(self):
        def open_url(req, timeout):
            if req.data:
                self.assertEqual(json.loads(req.data)['urlList'], [DE, EN])
                return Response(b'', 202, req.full_url)
            return Response((KEY+'\n').encode(), 200, req.full_url)
        accepted = m.send({DE: REV, EN: REV}, KEY, open_url)
        self.assertEqual(accepted, {DE: REV, EN: REV})
        self.assertEqual(m.merge_acknowledgements({'beispiel': NEW}, accepted),
                         {'beispiel': NEW, 'en/articles/example': REV})

    def test_rate_limit_does_not_acknowledge_unsent_pages(self):
        def limited(req, timeout):
            if req.data:
                raise HTTPError(req.full_url, 429, 'rate limit', {}, None)
            return Response(KEY.encode(), 200, req.full_url)
        self.assertEqual(m.send({DE: REV}, KEY, limited), {})

    def test_empty_manifest_needs_no_network(self):
        def no_network(*args, **kwargs):
            self.fail('unexpected request')
        self.assertEqual(m.send({}, KEY, no_network), {})

    def test_invalid_key_does_not_block_pages_build(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp)
            manifest = out / 'pending.json'
            m.build(out, manifest, '../not-a-key')
            self.assertEqual(json.loads(manifest.read_text()), {})
            self.assertEqual(list(out.iterdir()), [manifest])

    def test_bad_key_or_offsite_url_never_gets_posted(self):
        def no_network(*args, **kwargs):
            self.fail('unexpected request')
        with self.assertRaises(ValueError):
            m.send({DE: REV}, '../test', no_network)
        with self.assertRaises(ValueError):
            m.send({'https://other.invalid/artikel/beispiel/': REV}, KEY, no_network)
