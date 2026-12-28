import json, os, subprocess, sys, tempfile, shutil, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

class SearchIndex(unittest.TestCase):
    """The search index covers the whole site, not just articles, and carries a type for every document."""

    @classmethod
    def setUpClass(cls):
        cls.out = tempfile.mkdtemp(prefix='iw-search-')
        pages = {
            # a page the index does not know from its data sources: the build catch-all must add it
            'wissen/beispiel-ratgeber/index.html': '<html><head><title>Beispiel-Ratgeber | Intelligenz Welt</title>'
                '<meta name="description" content="Ein Ratgeber zu lokalen Modellen."></head><body>'
                '<header><nav class="menu"><a href="/news/">KI-News</a></nav></header>'
                '<h1>Beispiel-Ratgeber</h1><p>Lokale Modelle brauchen Arbeitsspeicher und eine passende Laufzeit. '
                'Diese Seite erklärt, wie man beides abschätzt und worauf man beim Quantisieren achtet.</p>'
                '<footer><a href="/impressum/">Impressum</a></footer></body></html>',
            # noindex pages and redirect stubs stay out of the index
            'impressum/index.html': '<html><head><title>Impressum | Intelligenz Welt</title>'
                '<meta name="robots" content="noindex,follow"><meta name="description" content="Impressum"></head>'
                '<body><p>Impressum und Anbieterkennzeichnung mit allen Angaben nach Paragraph 5 DDG.</p></body></html>',
            'artikel/alt/index.html': '<html><head><title>Seite verschoben</title>'
                '<meta http-equiv="refresh" content="0; url=/artikel/"></head><body><p>Weiter.</p></body></html>',
            # the English edition is not part of the German search
            'en/models/index.html': '<html><head><title>AI models | Intelligenz Welt</title>'
                '<meta name="description" content="English model portraits"></head><body><p>English edition.</p></body></html>',
        }
        for rel, html in pages.items():
            path = os.path.join(cls.out, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(html)
        subprocess.check_call([sys.executable, os.path.join(ROOT, 'tools', 'search.py'), cls.out])
        with open(os.path.join(cls.out, 'search-index.json'), encoding='utf-8') as f:
            cls.index = json.load(f)
        cls.by_url = {d['u']: d for d in cls.index['docs']}

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.out, ignore_errors=True)

    def test_every_document_has_a_type_and_a_title(self):
        types = {t['id'] for t in self.index['types']}
        self.assertIn('alle', types)
        for d in self.index['docs']:
            self.assertTrue(d['t'] and d['u'], d)
            self.assertIn(d['ty'], types - {'alle'}, d)

    def test_urls_are_unique(self):
        urls = [d['u'] for d in self.index['docs']]
        self.assertEqual(len(urls), len(set(urls)))

    def test_company_cards_are_indexed(self):
        d = self.by_url['/unternehmen/openai/']
        self.assertEqual(d['ty'], 'unternehmen')
        self.assertEqual(d['t'], 'OpenAI')
        self.assertTrue(d['d'])
        self.assertTrue(d['ini'])
        self.assertTrue(d['lg'], 'company card should carry its logo asset')

    def test_model_cards_are_indexed_with_their_company(self):
        d = self.by_url['/ki-modelle/gpt-6-astra/']
        self.assertEqual(d['ty'], 'modell')
        self.assertEqual(d['co'], 'OpenAI')
        self.assertTrue(d['d'])
        self.assertTrue(d['lg'], 'model card should carry its logo asset')
        self.assertIn('openai', d['g'].lower())

    def test_hub_pages_are_indexed(self):
        for url, ty in (('/unternehmen/', 'unternehmen'), ('/ki-modelle/', 'modell')):
            self.assertEqual(self.by_url[url]['ty'], ty)

    def test_catch_all_adds_built_pages(self):
        d = self.by_url['/wissen/beispiel-ratgeber/']
        self.assertEqual(d['ty'], 'wissen')
        self.assertEqual(d['t'], 'Beispiel-Ratgeber')
        self.assertIn('Arbeitsspeicher', d['x'])
        self.assertNotIn('KI-News', d['x'], 'page chrome must not end up in the search text')
        self.assertNotIn('Impressum', d['x'])

    def test_noindex_redirect_and_english_pages_stay_out(self):
        for url in ('/impressum/', '/artikel/alt/', '/en/models/'):
            self.assertNotIn(url, self.by_url)

    def test_index_runs_last_in_the_build(self):
        with open(os.path.join(ROOT, 'site', 'build.py'), encoding='utf-8') as f:
            build = f.read()
        calls = [l for l in build.splitlines() if 'subprocess.check_call' in l]
        self.assertIn('tools/search.py', calls[-1])

if __name__ == '__main__':
    unittest.main()
