from datetime import datetime, timezone
from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from articles import home_news
from iw_platform import patch_homepage_sections


def article(slug, title):
    published = datetime(2026, 12, 16, tzinfo=timezone.utc)
    return {'slug': slug, 'title': title, 'dek': 'Kurzfassung', 'section': 'news',
            'hero': {'alt': 'Bild'}, '_pub': published, 'published': published.isoformat()}


class HomepageSeoTest(unittest.TestCase):
    def test_brand_h1_stays_the_same_when_the_feature_changes(self):
        for title in ('Neue Modelle', 'Andere Schlagzeile'):
            with self.subTest(title=title):
                page = home_news([article('lead', title)], [], 1)
                self.assertEqual(re.findall(r'<h1>(.*?)</h1>', page), ['Intelligenz Welt'])
                self.assertIn(f'<h2>{title}</h2>', page)
                self.assertLess(page.index('<h1>'), page.index('class="hp-feature"'))

    def test_existing_utility_links_are_once_before_the_editorial_archive(self):
        page = patch_homepage_sections(home_news(
            [article('lead', 'Aufmacher')], [article('archiv', 'Archivartikel')], 2))
        self.assertLess(page.index('class="hp-feature"'), page.index('id="iwl-home"'))
        self.assertLess(page.index('id="iwl-home"'), page.index('id="neueste-artikel"'))
        self.assertLess(page.index('id="iwl-home"'), page.index('class="hp-pager"'))
        for url in ('/wissen/ki-lokal/', '/wissen/ki-mit-16-gb-ram/'):
            self.assertEqual(page.count(f'href="{url}"'), 1)
            self.assertLess(page.index(f'href="{url}"'), page.index('id="neueste-artikel"'))
