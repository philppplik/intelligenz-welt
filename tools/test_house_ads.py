"""Regression check for the original studio inventory after the house cards were withdrawn."""
import unittest
from ads_slots import patch


class StudioSlots(unittest.TestCase):
    def test_rail_class_does_not_drop_english_home_slots(self):
        page = ('<html><body><main id="main"><div class="w portraits{classes}"><h1>Title</h1>'
                '<section>' + '<article><h2>Story</h2></article>' * 8 + '</section></div></main><footer class="iwf"></footer></body></html>')
        old = patch(page.format(classes=''), False)
        new = patch(page.format(classes=' iw-rail-home'), False)
        self.assertEqual(new.replace(' iw-rail-home', ''), old)
        for name in ('top', 'inline', 'inline2', 'bottom'):
            self.assertIn(f'data-ad-slot="{name}"', new)
        self.assertIn('_ads/serve.js', new)
        self.assertNotIn('iwha-group', new)


if __name__ == '__main__':
    unittest.main()
