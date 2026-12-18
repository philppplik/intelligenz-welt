import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
import articles
from article_media import chart_error, chart_html


class ArticleMediaTests(unittest.TestCase):
    def setUp(self):
        self.chart = dict(t='chart', title='Results', caption='Out of 474', unit='Solved', category='System', maximum=474,
                          source=1, rows=[['<one>',438],['two',0]])

    def test_chart_escapes_links_and_keeps_exact_values(self):
        html = chart_html(self.chart, lambda t: t, 1)
        for text in ('&lt;one&gt;', '92.405%', '0.000%', '<td>438</td>', '0 bis 474', 'Quelle [1]', 'scope="row"'):
            self.assertIn(text, html)
        self.assertNotIn('<one>', html)

    def test_malformed_data_is_rejected(self):
        for change in [dict(rows=[['a',475],['b',0]]),dict(source=2),dict(maximum=0),dict(maximum=True),
                       dict(rows=[['a',False],['b',2]]),dict(rows=[[' a',1],['a ',2]]),dict(title='')]:
            with self.subTest(change=change):
                data = dict(self.chart, **change)
                self.assertIsNotNone(chart_error(data,1))
                with self.assertRaises(ValueError): chart_html(data,str,1)

    @patch.object(articles,'jpeg_size',return_value=(1100,580))
    def test_figure_alignment_and_legacy_default(self, _):
        figure=dict(t='figure',file='sample.jpg',caption='Caption',alt='Alt')
        for key in ('left','right','center'):
            with self.subTest(key=key):
                cls='fig' if key=='center' else 'fig fig-'+key
                self.assertIn(f'<figure class="{cls}">',articles.body_html({'body':[dict(figure,align=key)]}))
        self.assertIn('<figure class="fig">', articles.body_html({'body':[figure]}))

if __name__=='__main__': unittest.main()
