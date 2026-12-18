import datetime as dt
import json
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
import en_pilot

FIXED = dt.datetime(2026,12,14,18,tzinfo=dt.timezone.utc)
SLUG = 'test-fixture-never-publish'
ARTICLE = {
    'slug':SLUG, 'lang':'en', 'author':'philipp-paulik', 'type':'news',
    'title':'Local feed test: links & metadata',
    'dek':'A synthetic article used only to verify links, dates, citations, images and the English feed.',
    'published':'2026-12-14T17:00:00+00:00', 'modified':'2026-12-14T17:00:00+00:00',
    'tags':['fixture'], 'key_takeaways':['First point [1].','Second point [2].','Third point.'],
    'hero':{'alt':'A sample editorial graphic','caption':'Local test image only','ai_generated':False},
    'body':[{'t':'p','x':'This is a synthetic test and is not approved for publication. [1][2]'}, {'t':'h2','x':'What to check'}, {'t':'p','x':'Resolutions, canonical URL and source links.'}],
    'faq':[{'q':'Is this published?', 'a':'No. This is an isolated test fixture. [1]'}],
    'sources':[{'title':'Source 1','publisher':'Example','url':'https://example.com/'}, {'title':'Source 2','publisher':'Example','url':'https://example.org/'}],
}
BASE = 'https://intelligenz-welt.de'
PILOT = ('companies/openai','companies/anthropic','companies/google-deepmind','models/gpt-6-astra','models/claude-opus-5','models/claude-sonnet-5','models/gemini-4-argon')

class TestEnglishArticles(unittest.TestCase):
    def setUp(self):
        td=TemporaryDirectory(); self.addCleanup(td.cleanup); self.root=Path(td.name); self.out=self.root/'out'
        for d in ['content/en/articles','content/en/images','out/impressum','out/artikel/example']:
            (self.root/d).mkdir(parents=True)
        (self.out/'impressum/index.html').write_text('<!doctype html><html lang="de"><head><title>DE</title><link rel="alternate" type="application/rss+xml" title="Intelligenz Welt" href="/feed.xml"></head><body><header>Test</header><main>German shell</main><footer>Footer</footer></body></html>')
        (self.out/'artikel/example/index.html').write_text('German article unchanged')
        (self.out/'feed.xml').write_text('<rss><channel><title>German feed</title></channel></rss>')
        (self.out/'sitemap.xml').write_text('<urlset><url><loc>'+BASE+'/artikel/example/</loc></url></urlset>')
        shutil.copyfile(ROOT/'content/en/pilot.json',self.root/'content/en/pilot.json')
        q=next((ROOT/'content/images').glob('*-800.jpg')); full=q.with_name(q.name.replace('-800.jpg','.jpg'))
        shutil.copyfile(full,self.root/('content/en/images/'+SLUG+'.jpg'))
        shutil.copyfile(q,self.root/('content/en/images/'+SLUG+'-800.jpg'))
        patcher=patch.object(en_pilot,'ROOT',self.root);patcher.start();self.addCleanup(patcher.stop)

    def write(self,data):
        (self.root/('content/en/articles/'+SLUG+'.json')).write_text(json.dumps(data))

    def feed(self):
        return ET.parse(self.out/'en/feed.xml').findall('.//item')

    def test_empty_catalog_does_not_change_german_or_drop_portraits(self):
        paths=['feed.xml','sitemap.xml','artikel/example/index.html','impressum/index.html']
        before=[(self.out/x).read_bytes() for x in paths]
        en_pilot.main(self.out, FIXED)
        self.assertEqual(before,[(self.out/x).read_bytes() for x in paths])
        self.assertEqual([x.findtext('guid') for x in self.feed()],[BASE+'/en/'+x+'/' for x in PILOT])
        self.assertIn('No English articles yet.',(self.out/'en/articles/index.html').read_text())
        self.assertEqual(ET.parse(self.out/'en/news-sitemap.xml').getroot().__len__(),0)

    def test_article_reaches_english_outputs_and_keeps_pilot_items_intact(self):
        en_pilot.main(self.out,FIXED); before=list(map(ET.tostring,self.feed()))
        self.write(ARTICLE); en_pilot.main(self.out,FIXED)
        self.assertEqual(before,list(map(ET.tostring,self.feed()[1:])))
        item=self.feed()[0]; url=BASE+'/en/articles/'+SLUG+'/'
        self.assertEqual(item.findtext('guid'),url)
        self.assertEqual(item.findtext('title'),ARTICLE['title'])
        self.assertEqual(item.findtext('pubDate'),'Mon, 14 Dec 2026 17:00:00 +0000')
        self.assertIn('/assets/en-editorial/',item.find('{http://search.yahoo.com/mrss/}content').attrib['url'])
        self.assertIn(url,[x.text for x in ET.parse(self.out/'en/sitemap.xml').findall('.//{*}loc')])
        self.assertIn(url,[x.text for x in ET.parse(self.out/'en/news-sitemap.xml').findall('.//{*}loc')])
        html=(self.out/('en/articles/'+SLUG+'/index.html')).read_text()
        for fragment in ['lang="en"', 'href="'+url+'"', 'NewsArticle', 'FAQPage', 'href="#q1"', 'id="q2"', 'href="#cr1-', 'Back to reference', 'href="/en/feed.xml"', '-800.jpg']:
            self.assertIn(fragment,html)
        self.assertNotIn('hreflang="en"',html)
        self.assertEqual((self.out/'feed.xml').read_text(),'<rss><channel><title>German feed</title></channel></rss>')
        self.assertNotIn(SLUG,(self.out/'sitemap.xml').read_text())
        self.assertFalse((self.out/('artikel/'+SLUG)).exists())

    def test_home_contains_all_published_articles_once_without_edition_kicker(self):
        slugs = ['fixture-story-'+str(n) for n in range(9)]
        for s in slugs:
            folder=self.root/'content/en/images'
            shutil.copyfile(folder/(SLUG+'.jpg'),folder/(s+'.jpg'))
            (self.root/'content/en/articles'/(s+'.json')).write_text(json.dumps(dict(ARTICLE,slug=s)))
        en_pilot.main(self.out,FIXED)
        home=(self.out/'en/index.html').read_text()
        self.assertNotIn('English edition',home)
        self.assertIn('9 published articles',home)
        self.assertIn('Earlier articles',home)
        self.assertEqual(home.count('id="iw-home-rails"'),1)
        self.assertEqual(home.count('aria-label="Also new"'),1)
        self.assertEqual(home.count('id="en-tools-title"'),1)
        self.assertIn('href="/werkzeuge/lokale-ki-rechner/" hreflang="de"',home)
        self.assertNotIn('id="iw-home-rails"',(self.out/'en/articles/index.html').read_text())
        for s in slugs:
            self.assertEqual(home.count('href="/en/articles/'+s+'/"'),1)

    def test_future_article_is_not_exposed(self):
        future=dict(ARTICLE,published='2026-12-15T09:00:00+01:00',modified='2026-12-15T09:00:00+01:00')
        self.write(future); en_pilot.main(self.out,FIXED)
        self.assertEqual(len(self.feed()),7)
        self.assertFalse((self.out/('en/articles/'+SLUG)).exists())
        self.assertFalse((self.out/('assets/en-editorial/'+SLUG+'.jpg')).exists())

    def test_old_article_stays_in_normal_sitemap_outside_news_window(self):
        old=dict(ARTICLE,published='2026-12-10T09:00:00+01:00',modified='2026-12-10T09:00:00+01:00')
        self.write(old); en_pilot.main(self.out,FIXED)
        self.assertIn(SLUG,(self.out/'en/sitemap.xml').read_text())
        self.assertNotIn(SLUG,(self.out/'en/news-sitemap.xml').read_text())

    def test_production_omits_bad_english_but_keeps_last_good_independent_entries(self):
        self.write(ARTICLE)
        other='valid-english-story'
        folder=self.root/'content/en/images'
        shutil.copyfile(folder/(SLUG+'.jpg'),folder/(other+'.jpg'))
        (self.root/'content/en/articles'/(other+'.json')).write_text(json.dumps(dict(ARTICLE,slug=other)))
        self.write(dict(ARTICLE,lang='de'))
        de=self.out/'feed.xml'; before=de.read_bytes()
        with patch('sys.stderr') as log:
            en_pilot.main(self.out,FIXED,strict=False)
            self.assertIn(SLUG, str(log.write.call_args_list))
        self.assertEqual(before,de.read_bytes())
        self.assertEqual(len(self.feed()),8)
        self.assertEqual(self.feed()[0].findtext('guid'),BASE+'/en/articles/'+other+'/')
        self.assertNotIn(SLUG,(self.out/'en/feed.xml').read_text())
        self.assertFalse((self.out/('en/articles/'+SLUG)).exists())

    def test_invalid_lang_or_source_citation_fails_before_rendering(self):
        for bad in (dict(ARTICLE,lang='de'),dict(ARTICLE, key_takeaways=['One [4].','Two','Three'])):
            with self.subTest(bad=bad):
                self.write(bad)
                with self.assertRaisesRegex(ValueError,'test-fixture-never-publish.json'):
                    en_pilot.main(self.out,FIXED)
        self.assertFalse((self.out/'en/articles/index.html').exists())

if __name__=='__main__': unittest.main()
