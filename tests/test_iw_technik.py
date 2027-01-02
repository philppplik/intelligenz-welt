import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import articles
import iw_technik


class TechnikRoutingTests(unittest.TestCase):
    def test_tech_article_url_and_section(self):
        a = {'section': 'technik-hardware-heimnetz', 'slug': 'fritzbox-wlan-verbessern'}
        self.assertTrue(articles.is_tech(a))
        self.assertEqual(articles.article_path(a), '/technik/hardware-heimnetz/fritzbox-wlan-verbessern/')
        self.assertEqual(articles.section_path(a['section']), '/technik/hardware-heimnetz/')
        self.assertEqual(articles.brand_name(a), 'Intelligenz Technik')

    def test_iw_article_url_unchanged(self):
        a = {'section': 'news', 'slug': 'modell-start'}
        self.assertFalse(articles.is_tech(a))
        self.assertEqual(articles.article_path(a), '/artikel/modell-start/')
        self.assertEqual(articles.section_path('news'), '/thema/news/')
        self.assertEqual(articles.brand_name(a), 'Intelligenz Welt')

    def test_all_rubrics_registered(self):
        self.assertEqual(len(iw_technik.RUBRICS), 5)
        for section, slug, *_ in iw_technik.RUBRICS:
            self.assertIn(section, articles.SECTIONS)
            self.assertEqual(articles.TECH_RUBRICS[section], slug)


class TechnikEmitTests(unittest.TestCase):
    def test_emit_builds_hubs_presse_feeds_and_sitemap(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / 'root'
            (root / 'content' / 'articles').mkdir(parents=True)
            sample = {
                'slug': 'windows-update-haengt', 'section': 'technik-betriebssysteme',
                'title': 'Windows-Update hängt: So geht es weiter',
                'dek': 'Wenn das Windows-Update stehen bleibt, helfen diese Schritte in der richtigen Reihenfolge weiter.',
                'published': '2026-12-30T07:00:00+01:00', 'modified': '2026-12-30T07:00:00+01:00',
            }
            (root / 'content' / 'articles' / 'windows-update-haengt.json').write_text(
                json.dumps(sample), encoding='utf-8')
            out = Path(td) / 'out'
            out.mkdir()
            (out / 'sitemap.xml').write_text(
                '<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"></urlset>',
                encoding='utf-8')
            (out / 'llms.txt').write_text('# Intelligenz Welt\n', encoding='utf-8')
            pages = {}

            def fake_page(path, title, desc, body, ld=None, typ='website', og=None, act='',
                          robots='index,follow'):
                pages[path] = (title, desc, body, ld)
                return 'https://intelligenz-welt.de' + path

            paths = iw_technik.emit(fake_page, str(out), 'https://intelligenz-welt.de', root=root)
            for expected in ('/technik/', '/technik/betriebssysteme/', '/technik/software-office/',
                             '/technik/sicherheit-datenschutz/', '/technik/smartphones-tablets/',
                             '/technik/hardware-heimnetz/', '/presse/', '/presse/intelligenz-welt/',
                             '/presse/intelligenz-technik/'):
                self.assertIn(expected, pages)
                self.assertIn(expected, paths)
            self.assertIn('von Intelligenz Welt', iw_technik.technik_header('/technik/'))
            self.assertIn('von Intelligenz Welt', iw_technik.technik_footer())
            self.assertIn('ComputerWissen ohne Fachchinesisch', pages['/technik/'][2])
            self.assertIn('windows-update-haengt', pages['/technik/betriebssysteme/'][2])
            self.assertIn('Würfel', pages['/presse/intelligenz-technik/'][2])
            feed = (out / 'technik' / 'feed.xml').read_text(encoding='utf-8')
            self.assertIn('/technik/betriebssysteme/windows-update-haengt/', feed)
            self.assertTrue((out / 'technik' / 'betriebssysteme' / 'feed.xml').exists())
            self.assertTrue((out / 'presse' / 'intelligenz-technik-pressekit.zip').exists())
            self.assertTrue((out / 'presse' / 'intelligenz-welt-pressekit.zip').exists())
            sitemap = (out / 'sitemap.xml').read_text(encoding='utf-8')
            self.assertIn('https://intelligenz-welt.de/technik/', sitemap)
            self.assertIn('/technik/', (out / 'llms.txt').read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
