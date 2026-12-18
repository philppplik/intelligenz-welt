"""Run: python -m unittest discover -s tools -p test_house_ads.py"""
import tempfile
import unittest
from pathlib import Path

import house_ads as house
from ads_slots import main as apply_ads, patch as patch_slots
from exit_intent import attach as attach_exit_hint


HEAD = '<!doctype html><html><head><title>Fixture</title></head><body>'
TAIL = '<footer class="iwf"></footer></body></html>'
DE = HEAD + '<section class="hp-feature"></section><section class="mtr"></section>' + TAIL
EN = (HEAD + '<main id="main"><section aria-labelledby="en-home-stories"><h2 id="en-home-stories">Articles</h2>'
      '<a href="#en-home-archive">Jump to earlier articles</a><div class="cards">Latest articles</div>'
      '<section class="en-home-archive" aria-labelledby="en-home-archive"><h3 id="en-home-archive">Earlier articles</h3>'
      '</section></section><h2>Company and model portraits</h2></main>' + TAIL)


class HouseAds(unittest.TestCase):
    def write_fixture(self, out):
        for motif in (*house.MOTIFS['de'], *house.MOTIFS['en']):
            for _, route in motif.links:
                p = out / route.lstrip('/')
                if route.endswith('/'):
                    p /= 'index.html'
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text('fixture', encoding='utf-8')
        out.joinpath('index.html').write_text(DE, encoding='utf-8')
        out.joinpath('en/index.html').write_text(EN, encoding='utf-8')

    def test_bilingual_groups_keep_existing_ads_and_all_six_targets(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)
            self.write_fixture(out)
            apply_ads(out)
            de = out.joinpath('index.html').read_text()
            en = out.joinpath('en/index.html').read_text()
            self.assertIn('data-ad-slot="top"', de)
            self.assertIn('data-ad-slot="top"', en)
            self.assertIn('_ads/serve.js', de)
            self.assertIn('_ads/serve.js', en)
            self.assertLess(de.index('hp-feature'), de.index('class="iwha-group"'))
            self.assertLess(en.index('Jump to earlier articles'), en.index('class="iwha-group"'))
            self.assertLess(en.index('Latest articles'), en.index('class="iwha-group"'))
            self.assertLess(en.index('class="iwha-group"'), en.index('<h3 id="en-home-archive"'))
            for page, lang, label in [(de, 'de', 'Anzeige'), (en, 'en', 'Advertisement')]:
                self.assertEqual(page.count(f'<span>{label}</span>'), 3)
                for i, color in enumerate(house.COLORS):
                    self.assertEqual(page.count(f'data-color="{color}"'), 1)
                    route = house.route(lang, i)
                    self.assertEqual(page.count(f'href="{route}"'), 1)
                    lp = out.joinpath(route.lstrip('/'), 'index.html').read_text()
                    self.assertIn(f'lang="{lang}"', lp)
                    self.assertIn('noindex,follow', lp)
                    self.assertNotIn('<script', lp)
                    self.assertNotIn('data-ad-slot', lp)
                    for _, target in house.MOTIFS[lang][i].links:
                        self.assertIn(f'href="{target}"', lp)
            apply_ads(out)
            self.assertEqual(out.joinpath('index.html').read_text(), de)
            self.assertEqual(out.joinpath('en/index.html').read_text(), en)

    def test_english_without_archive_shows_ads_after_articles(self):
        preview = HEAD + '<main id="main">Articles<h2>Company and model portraits</h2></main>' + TAIL
        card_page = house.insert_home(preview, 'en')
        self.assertLess(card_page.index('Articles'), card_page.index('iwha-group'))
        self.assertLess(card_page.index('iwha-group'), card_page.index('Company and model portraits'))

    def test_rail_variant_does_not_remove_english_studio_inventory(self):
        stories = '<section>' + '<article><h2>Story</h2></article>' * 8 + '</section>'
        template = HEAD + '<main id="main"><div class="w portraits{classes}"><h1>Title</h1>' + stories + '</div></main>' + TAIL
        without_rails = patch_slots(template.format(classes=''), False)
        with_rails = patch_slots(template.format(classes=' iw-rail-home'), False)
        self.assertEqual(with_rails.replace(' iw-rail-home', ''), without_rails)
        for name in ('top', 'inline', 'inline2', 'bottom'):
            self.assertIn(f'data-ad-slot="{name}"', with_rails)
        self.assertIn('_ads/serve.js', with_rails)

    def test_release_exit_pass_skips_only_house_landing_pages(self):
        for lang, motifs in house.MOTIFS.items():
            for i, _ in enumerate(motifs):
                page = house.landing(lang, i)
                self.assertEqual(attach_exit_hint(page, house.route(lang, i)), page)
        self.assertIn('id="iw-exit"', attach_exit_hint(DE, '/'))

    def test_missing_target_fails_before_writing_house_ads(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)
            self.write_fixture(out)
            out.joinpath('en/articles/index.html').unlink()
            with self.assertRaisesRegex(ValueError, 'Missing house-ad landing-page link: /en/articles/'):
                house.build(out)
            self.assertEqual(out.joinpath('index.html').read_text(), DE)
            self.assertFalse(out.joinpath('entdecken').exists())


if __name__ == '__main__':
    unittest.main()
