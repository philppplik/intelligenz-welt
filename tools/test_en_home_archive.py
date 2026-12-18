"""Regression tests for the compact English homepage archive."""
import unittest
from datetime import datetime
from unittest.mock import patch

import en_articles as articles


class EnglishArchiveTests(unittest.TestCase):
    def render(self, count):
        rows = [{'slug': f'archive-test-{i}', 'title': f'Article {i}',
                 'published': '2026-12-18T09:00:00+00:00'} for i in range(count)]
        with patch.object(articles, 'img', return_value=''):
            for row in rows:
                row['dek'] = 'Summary'
                row['_published'] = datetime.fromisoformat(row['published'])
            return articles.home_articles(rows)

    def test_long_archive_keeps_all_urls_and_opens_natively(self):
        html = self.render(27)
        short, remainder = html.split('<details class="en-home-more">', 1)
        self.assertEqual(short.count('<li>'), 12)
        self.assertEqual(remainder.count('<li>'), 9)
        self.assertIn('<summary>', remainder)
        self.assertIn('Show more (9)', remainder)
        self.assertNotIn('<script', html)
        self.assertIn('href="#en-home-archive"', short)
        for i in range(27):
            self.assertEqual(html.count(f'href="/en/articles/archive-test-{i}/"'), 1)

    def test_do_not_render_disclosure_when_everything_fits(self):
        html = self.render(18)
        self.assertEqual(html.count('<li>'), 12)
        self.assertNotIn('<details', html)
        self.assertNotIn('en-home-archive', self.render(6))


if __name__ == '__main__':
    unittest.main()
