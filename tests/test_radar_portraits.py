import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from portrait_data import load_portraits
from radar_portraits import model_label, portrait_links
from report_visuals import trend_bars


class RadarPortraitTests(unittest.TestCase):
    def test_exact_editorial_match_only(self):
        links = portrait_links(load_portraits())
        self.assertEqual(links['google/magenta-realtime-3'], '/ki-modelle/magenta-realtime-3/')
        for repo in ('fork/magenta-realtime-3', 'google/magenta-realtime-3-GGUF', 'unknown/X'):
            self.assertEqual(model_label(repo, '<other>', links), '&lt;other&gt;')
        self.assertEqual(portrait_links({'models': []}), {})

    def test_web_chart_uses_internal_link_not_upstream(self):
        repo = 'google/magenta-realtime-3'
        model = {'id': repo, 'url': 'https://huggingface.co/' + repo, 'likes': 10, 'tag': None}
        chart = trend_bars([model], portraits=portrait_links(load_portraits()))
        self.assertIn('href="/ki-modelle/magenta-realtime-3/"', chart)
        self.assertNotIn('huggingface.co/', chart)
        self.assertNotIn('<a ', trend_bars([model], portraits={}).split('<div class="cap">')[0])
