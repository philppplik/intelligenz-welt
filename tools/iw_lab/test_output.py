"""Integration checks against a full local IW build. python tools/iw_lab/test_output.py site/out"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
BASE = 'https://intelligenz-welt.de'
OUT = Path(sys.argv[1])
KINDS = ('kostenlose-ki-tools','ki-api','ki-lokal','chatgpt-alternativen','ki-prompts','ki-bildgeneratoren','ki-agenten','ki-recherche','ki-api-kosten','ki-im-buero')
ROUTES = ('/rubriken/', '/ki-chat/', '/wissen/') + tuple('/wissen/'+k+'/' for k in KINDS) + tuple('/werkzeuge/'+k+'/' for k in ('text-zusammenfassen','text-einfach-erklaeren','e-mail-entwurf'))

class Check(HTMLParser):
    def __init__(self, h):
        super().__init__()
        self.tags = []
        self.feed(h)
    def handle_starttag(self, name, attrs): self.tags.append((name, dict(attrs)))
    def get(self, tag, attr): return [a[attr] for n,a in self.tags if n == tag and attr in a]
    def members(self, name): return [a for n,a in self.tags if n == name]

sitemap = [x.text for x in ET.parse(OUT/'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
news = [x.text for x in ET.parse(OUT/'news-sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
docs = {a['u'] for a in json.loads((OUT/'search-index.json').read_text(encoding='utf-8'))['docs']}
home = (OUT/'index.html').read_text(encoding='utf-8')
assert all(f'href="{r}"' in home for r in ("/rubriken/", "/wissen/", "/wissen/ki-lokal/"))
# Desktop and mobile both render the same header menu. Inspect the built site,
# including separately generated shells, without mistaking editorial links for navigation.
for page_file in OUT.rglob('*.html'):
    html = page_file.read_text(encoding='utf-8')
    for shell in re.findall(r'<(header|footer)\b[^>]*>(.*?)</\1>', html, re.S|re.I):
        for href in Check(shell[1]).get('a','href'):
            parsed = urlsplit(href)
            if parsed.netloc not in ('', 'intelligenz-welt.de', 'www.intelligenz-welt.de'):
                continue
            assert parsed.path.rstrip('/') != '/ki-chat', (page_file.relative_to(OUT), shell[0], href)
titles = []
for r in ROUTES:
    h=(OUT/r.strip('/')/'index.html').read_text(encoding='utf-8')
    if r != '/rubriken/':  # Independent editorial coverage may mention the provider.
        product=re.search(r'<main\b.*?</main>',h,re.S)[0]
        assert 'openrouter' not in product.lower(), r
    ch=Check(h)
    assert len(ch.members('h1')) == 1, r
    canon = [a.get('href') for a in ch.members('link') if a.get('rel')=='canonical']
    assert canon == [BASE+r], (r,canon)
    assert sitemap.count(BASE+r)==1 and BASE+r not in news and r in docs, r
    assert [a.get('content') for a in ch.members('meta') if a.get('name')=='robots'] == ['index,follow,max-image-preview:large'], r
    titles.append(re.search(r'<title>(.*?)</title>',h)[1])
    for s in re.findall(r'<script type="application/ld\+json">(.*?)</script>',h,re.S): json.loads(s)
    for u in ch.get('a','href'):
        if not u.startswith('/') or u.startswith('//'): continue
        p=urlsplit(u).path.lstrip('/')
        dest=OUT/p
        assert (dest/'index.html').exists() or dest.is_file(), (r,u)
assert len(set(titles))==len(titles)
assert all(f'href="/wissen/{k}/"' in (OUT/'wissen/index.html').read_text(encoding='utf-8') for k in KINDS)
retired=(OUT/'wissen/openrouter/index.html').read_text(encoding='utf-8')
assert 'noindex,follow' in retired and 'url=/wissen/ki-api/' in retired and BASE+'/wissen/openrouter/' not in sitemap and '/wissen/openrouter/' not in docs
lab = (OUT/'ki-chat/index.html').read_text(encoding='utf-8')
assert not Check(lab).members('textarea'), 'Production default must not accept freetext'
assert 'kein KI-Modell aufgerufen' in lab
assert not re.search(r'fetch\(|XMLHttpRequest|sendBeacon|localStorage|openrouter.ai', (OUT/'assets/iw-lab/lab.js').read_text())
print(f'Platform checks passed: {len(ROUTES)} routes, canonical, sitemap, search, structured data and internal links.')
