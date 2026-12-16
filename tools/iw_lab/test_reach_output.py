"""Validate the public reach pass: python tools/iw_lab/test_reach_output.py site/out."""
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from iw_reach import GUIDE, PILLAR, READING
out=Path(sys.argv[1])
base='https://intelligenz-welt.de'
def read(path):
    return (out / path.strip('/') / 'index.html').read_text(encoding='utf-8')
def has(s,url):
    assert f'href="{url}"' in s, url
guide=read(GUIDE)
pillar=read(PILLAR)
for path in ('/','/rubriken/'):
    has(read(path),GUIDE); has(read(path),PILLAR)
for path,_,_ in READING:
    has(pillar,path)
    assert 'data-iw-pillar-link' in read(path),path
    has(read(path),PILLAR)
assert guide.count('<h1>')==1 and guide.count('rel="canonical"')==1
assert f'rel="canonical" href="{base}{GUIDE}"' in guide
assert sum(x.text==base+GUIDE for x in ET.parse(out/'sitemap.xml').iter() if x.tag.endswith('}loc'))==1
ns = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
entries = {el.findtext(ns+'loc'): el for el in ET.parse(out/'sitemap.xml').getroot()}
assert base+'/suche/' not in entries
search = read('/suche/')
assert '<meta name="robots" content="noindex,follow">' in search
assert 'rel="canonical" href="'+base+'/suche/"' in search and 'action="/suche/"' in search
assert '<meta name="robots" content="index,follow,max-image-preview:large">' in read('/')
for path in ('/', '/artikel/', '/impressum/', '/datenschutz/'):
    assert entries[base+path].find(ns+'lastmod') is None, path
assert entries[base+'/thema/news/'].findtext(ns+'lastmod')
assert entries[base+'/artikel/qwenputer-risc-v-cpu-qwen-gewichte/'].findtext(ns+'lastmod')

for tag in re.findall(r'<script type="application/ld\+json">(.*?)</script>',guide,re.S):
    json.loads(tag)
assert any(x['u']==GUIDE for x in json.loads((out/'search-index.json').read_text())['docs'])
assert '<caption>' in guide and guide.count('scope="row"')==4
for href in ['benchmark.py','arbeitsblatt.html','guide.css','modellvergleich.svg']:
    url='/assets/ki-16-gb/'+href
    has(guide,url); assert (out / url.strip('/')).is_file()
for href in re.findall(r'<a[^>]* href="([^"]+)"',guide):
    u=urlsplit(href)
    if not u.netloc and (href.startswith('/') or href.startswith('#')):
        folder=(out/u.path.strip('/')) if u.path else (out/GUIDE.strip('/'))
        f=folder if folder.is_file() else folder/'index.html'
        assert f.is_file(),href
        if u.fragment:
            assert f'id="{u.fragment}"' in f.read_text(encoding='utf-8'), href
if '--seo-deploy' not in sys.argv:
    changes={
     '/artikel/anthropic-ipo-preisspanne-70-78-dollar/':('Anthropic IPO','83 US-Dollar'),
     '/unternehmen/anthropic/':('Was ist Anthropic?', 'Wer steckt hinter Claude?'),
     '/ki-modelle/glm-5-3/':('GLM-5.3 von Z.ai','1,40 US-Dollar'),
     '/artikel/qwenputer-risc-v-cpu-qwen-gewichte/':('Was ist Qwenputer?','kein physischer Computer'),
     '/ki-modelle/mistral-ocr-4-1/':('Mistral OCR 4.1: PDFs','/v1/ocr'),
    }
    for path,(t,ans) in changes.items():
        h=read(path)
        assert t in re.search(r'<title>(.*?)</title>',h)[1] and ans in h,path
        assert f'rel="canonical" href="{base}{path}"' in h, path
for source, target in (
    ('/wissen/ki-agenten/', '/artikel/agentic-eval-aufbau-pflege-leitfaden/'),
    ('/wissen/ki-agenten/', '/artikel/agenten-schwaerme-tempo-statt-qualitaet/'),
    ('/unternehmen/anthropic/', '/artikel/anthropic-neuronen-interpretierbarkeit-audit/'),
    ('/unternehmen/amazon/', '/artikel/amazon-ergo-open-weights-coding-modell/'),
):
    has(read(source), target)
    assert 'rel="canonical" href="'+base+target+'"' in read(target)
print('Pillar links, RAM guide, crawl metadata, downloads and contextual links verified.')
