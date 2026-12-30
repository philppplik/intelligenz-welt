"""English editor input. Independent of the German article catalog and output."""
from datetime import datetime, timezone, timedelta
import email.utils
import json
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import urlsplit
from xml.sax.saxutils import escape

import articles as shared

BASE = 'https://intelligenz-welt.de'
LIST = '/en/articles/'
ASSET = '/assets/en-editorial/'
IMAGE_NS = 'http://www.google.com/schemas/sitemap-image/1.1'
SCHEMA = 'https://schema.org'
NEWS_NS = 'http://www.google.com/schemas/sitemap-news/0.9'
TYPES = {'news': 'NewsArticle', 'analysis': 'NewsArticle', 'explainer': 'Article'}
SLUG = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*\Z')
CITE = re.compile(r'\[\^?(\d+)(?:\s*(?:,|–|-)\s*\d+)*\]')
CSS = '''<style>
.en-stories{margin:24px 0 36px}.en-stories .p-card{padding:18px}.en-stories img{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;border-radius:8px}.en-stories time,.en-article .en-byline{color:var(--mut);font-size:.86rem}.en-article{max-width:780px;margin:0 auto;padding:0 0 32px;overflow-wrap:anywhere}.en-article figure{margin:24px 0}.en-article figure img{display:block;width:100%;height:auto;border-radius:12px}.en-article figcaption{color:var(--mut);font-size:.85rem;margin-top:8px}.en-article a,.en-stories .p-link{text-decoration:underline;text-underline-offset:3px}.en-article h2{margin:28px 0 10px}.en-article .tw,.en-article pre{max-width:100%;overflow-x:auto}.en-article details{border:1px solid var(--line);border-radius:8px;padding:8px 12px;margin:8px 0}.en-article .cr a{padding-inline:1px}.en-article blockquote{margin:26px 0;padding:16px 20px 15px;border:0;border-left:3px solid var(--ac);border-radius:0 10px 10px 0;background:var(--soft);color:var(--fg);font-style:italic;line-height:1.6}.en-article blockquote p{margin:0}.en-article blockquote cite{display:block;margin-top:11px;font-style:normal;font-size:.88rem;line-height:1.4;color:var(--mut)}.en-article .callout{padding:12px 16px;background:var(--soft);border:1px solid var(--line);border-radius:8px}.en-article .en-dek{font-size:1.2rem;color:var(--mut)}
.en-home-archive{margin:26px 0 36px}#en-home-archive{scroll-margin-top:88px}.en-home-archive ul{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));list-style:none;padding:0;gap:0 24px}.en-home-archive li{display:flex;flex-direction:column;gap:3px;border-top:1px solid var(--line);padding:12px 0;overflow-wrap:anywhere}.en-home-archive li a{font-weight:650}.en-home-archive li a:hover{text-decoration:underline}.en-home-archive time,.en-home-count{font-size:.9rem;color:var(--mut)}@media(max-width:650px){.en-home-archive ul{grid-template-columns:minmax(0,1fr)}}
.en-home-archive .en-home-more summary{display:list-item;width:fit-content;max-width:100%;cursor:pointer;border:1px solid var(--line);border-radius:8px;background:var(--soft);color:var(--acd);font-weight:700;padding:8px 12px}
.en-home-more summary:hover{text-decoration:underline;text-underline-offset:3px}.en-home-more summary:focus-visible{outline:2px solid var(--ac);outline-offset:3px}
.en-home-more:not([open]) .en-home-less,.en-home-more[open] .en-home-expand{display:none}
</style><noscript><style>body:has(.en-home-archive)>header{position:static}</style></noscript>'''
esc = shared.E


def require(cond, field):
    if not cond:
        raise ValueError(field)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def web_url(value):
    if not text(value) or any(c.isspace() for c in value):
        return False
    u = urlsplit(value)
    return u.scheme == 'https' and bool(u.hostname) and not (u.username or u.password)


def path(a):
    return LIST + a['slug'] + '/'


def public_img(a, thumbnail=False):
    return ASSET + a['slug'] + ('-800' if thumbnail and a['_thumb'] else '') + '.jpg'


def load(root, now=None, *, strict=True):
    now = now or datetime.now(timezone.utc)
    articles, errors = [], []
    directory = root / 'content/en/articles'
    for f in sorted(directory.glob('*.json')):
        try:
            a = json.loads(f.read_text(encoding='utf-8'))
            require(a['slug'] == f.stem and SLUG.fullmatch(f.stem), 'slug must match the lowercase kebab-case filename')
            require(a['lang'] == 'en', 'lang must be en')
            require(a['author'] == 'philipp-paulik', 'author must be philipp-paulik')
            require(a['type'] in TYPES, 'type must be news, analysis or explainer')
            require(text(a['title']) and len(a['title']) <= 110, 'title must have 1–110 characters')
            require(text(a['dek']) and 60 <= len(a['dek']) <= 300, 'dek must have 60–300 characters')
            for k in ('published', 'modified'):
                a['_'+k] = datetime.fromisoformat(a[k]); require('T' in a[k] and a['_'+k].utcoffset() is not None, k + ' must be ISO 8601 with a time and timezone')
            require(a['_modified'] >= a['_published'], 'modified cannot precede published')
            require(a['_published'] > now or a['_modified'] <= now, 'modified date lies in the future')
            for k, minimum in [('tags', 1), ('key_takeaways', 3)]:
                require(isinstance(a[k], list) and len(a[k]) >= minimum and all(text(x) for x in a[k]), k + ' needs at least ' + str(minimum) + ' nonempty strings')
            require(isinstance(a['sources'], list) and len(a['sources']) >= 2, 'at least two sources required')
            require(all(text(s['title']) and text(s['publisher']) and web_url(s['url']) for s in a['sources']), 'sources need title, publisher and valid HTTPS URLs')
            require(all(not s.get('accessed') or text(s['accessed']) for s in a['sources']), 'source accessed date must be text')
            require(len({s['url'] for s in a['sources']}) == len(a['sources']), 'duplicate source URL')
            h = a['hero']; require(all(text(v) for k,v in h.items() if k.startswith('credit')), 'credits must be nonempty strings'); require(text(h['alt']) and text(h['caption']) and isinstance(h['ai_generated'], bool), 'hero requires alt, caption and a boolean ai_generated')
            shared.errors.clear(); shared.valid_credit(h, a['slug'], 'hero'); require(not shared.errors, '; '.join(shared.errors))
            folder = root / 'content/en/images'; master = folder / (f.stem + '.jpg'); thumb = folder / (f.stem + '-800.jpg')
            require(master.is_file() and shared.jpeg_size(master)==(1600,900) and master.stat().st_size<=350*1024, 'hero must be a 1600x900 JPEG, max 350 KB')
            require(not thumb.exists() or (thumb.is_file() and shared.jpeg_size(thumb)==(800,450)), 'thumbnail must be an 800x450 JPEG')
            a['_master'] = master; a['_thumb'] = thumb if thumb.is_file() else None
            require(isinstance(a['body'], list) and any(b.get('t') == 'p' for b in a['body']), 'body must contain a paragraph')
            copy = list(a['key_takeaways'])
            for b in a['body']:
                t = b['t']
                if t in ('p','h2','h3','blockquote','callout','code','quote'):
                    require(text(b['x']), t + ' needs text')
                    if t=='callout': require(not b.get('title') or text(b['title']), 'callout title must be text')
                    if t=='quote':
                        require(not b.get('cite') or text(b['cite']), 'quote attribution must be text')
                        require(not b.get('url') or web_url(b['url']), 'quote URL must be HTTPS')
                        require(not b.get('url') or text(b.get('cite')), 'linked quote needs attribution')
                    if t != 'code': copy.append(b['x'])
                elif t in ('ul','ol'):
                    require(isinstance(b['items'],list) and b['items'] and all(text(x) for x in b['items']), t + ' needs nonempty items'); copy.extend(b['items'])
                else: raise ValueError('unsupported body block: '+t)
            faq = a.get('faq', []); require(isinstance(faq, list) and all(text(x['q']) and text(x['a']) for x in faq), 'faq requires a list of q/a pairs')
            copy.extend(q['a'] for q in faq)
            require(not any(re.search(r'\]\(//', x) for x in copy), 'protocol-relative links are not supported')
            refs = [int(n) for x in copy for c in CITE.finditer(x) for n in re.findall(r'\d+', c[0])]
            require(refs and all(1<=n<=len(a['sources']) for n in refs), 'use numbered citations [1], [2] in copy and keep them within the source list')
            if a['_published'] <= now: articles.append(a)
        except (ValueError, KeyError, OSError, TypeError, AttributeError, IndexError) as e:
            errors.append(f'{f.name}: {e}')
    if errors:
        if strict: raise ValueError('English editorial input:\n'+'\n'.join(errors))
        for error in errors:
            # Keep valid EN stories and DE output; rejected filenames are visible in the build log.
            print('English article omitted: '+repr(error),file=sys.stderr)
    return sorted(articles, key=lambda a:(a['_published'],a['slug']), reverse=True)


def dateview(a):
    return a['_published'].astimezone(timezone.utc).strftime('%b %d, %Y, %H:%M UTC')


def img(a, card=False):
    source = public_img(a, card)
    opt = (' srcset="%s 800w, %s 1600w" sizes="(min-width: 1200px) 1050px, (max-width: 800px) 100vw, 760px"' % (public_img(a,True),public_img(a))) if a['_thumb'] and not card else ''
    return '<img src="%s" alt="%s" width="1600" height="900"%s%s>' % (source,esc(a['hero']['alt']),opt,' loading="lazy"' if card else ' fetchpriority="high"')


def story_card(a):
    return ('<article class="p-card">'+img(a,True)+'<h2><a href="'+path(a)+'">'+esc(a['title'])+'</a></h2><p>'
            +esc(a['dek'])+'</p><time datetime="'+esc(a['published'])+'">'+dateview(a)+'</time></article>')


def cards(articles):
    if not articles:
        return '<p>No English articles yet. <a class="p-link" href="/en/feed.xml">Subscribe to the English RSS feed</a> for new articles and selected portraits.</p>'
    return '<div class="p-grid en-stories">'+''.join(map(story_card,articles))+'</div>'


def home_featured(articles):
    main=''.join(map(story_card,articles[:3]))
    sidebar=''
    if articles[3:]:
        sidebar=('<aside class="iw-rail-right" aria-label="Also new"><div class="iw-rail-panel">'
                 '<p class="iw-rail-label">Also new</p>'+''.join(map(story_card,articles[3:]))+'</div></aside>')
    return '<div class="p-grid en-stories en-home-featured">'+main+sidebar+'</div>'


def home_articles(articles):
    """Use the complete set of published English articles, without loading every hero."""
    lead, rest = articles[:6], articles[6:]
    if not articles:
        return cards(articles)
    more = ''
    if rest:
        def listing(items):
            return ('<ul>'+''.join(f'<li><a href="{path(a)}">{esc(a["title"])}</a>'
                                  f'<time datetime="{esc(a["published"])}">{dateview(a)}</time></li>'
                                  for a in items)+'</ul>')

        visible, hidden = rest[:12], rest[12:]
        more = ('<section class="en-home-archive" aria-labelledby="en-home-archive">'
                '<h3 id="en-home-archive">Earlier articles</h3>'+listing(visible))
        if hidden:
            more += (f'<details class="en-home-more"><summary><span class="en-home-expand">Show more ({len(hidden)})</span>'
                     '<span class="en-home-less">Show fewer articles</span></summary>'+listing(hidden)+'</details>')
        more += '</section>'
    jump = '<a class="p-link" href="#en-home-archive">Jump to earlier articles ↓</a> · ' if rest else ''
    return (f'<p class="en-home-count">{len(articles)} published {"article" if len(articles)==1 else "articles"} · '
            +jump+'<a class="p-link" href="/en/articles/">Article index →</a></p>'+home_featured(lead)+more)


def page(a):
    shared.NSRC[0] = len(a['sources'])
    I = shared.inline
    h = a['hero']; byline = '<a href="/redakteur/philipp-paulik/" hreflang="de">Philipp Paulik</a>'
    credit = shared.photo_credit(h)
    caption = esc(h['caption'])
    if credit:
        caption += ' · © %s, <a href="%s" rel="noopener">%s</a>, <a href="%s" rel="noopener">original image</a>'%(esc(credit['author']),esc(credit['license_url']),esc(credit['license']),esc(credit['source_url']))
    elif h['ai_generated'] and not h.get('illustrative'): caption += ' · AI-generated illustration'
    elif h.get('credit'): caption += ' · '+esc(h['credit'])
    b = ''
    for k in a['body']:
        t = k['t']
        if t in ('p','h2','h3','blockquote'): b += f'<{t}>{I(k["x"])}</{t}>'
        if t in ('ul','ol'): b += f'<{t}>'+''.join('<li>'+I(x)+'</li>' for x in k['items'])+f'</{t}>'
        if t=='quote':
            who=esc(k.get('cite','')); u=k.get('url')
            if who and u: who='<a href="'+esc(u)+'" rel="noopener">'+who+'</a>'
            b += '<blockquote><p>'+I(k['x'])+'</p>'+('<cite>'+who+'</cite>' if who else '')+'</blockquote>'
        if t=='code': b += '<pre><code>'+esc(k['x'])+'</code></pre>'
        if t=='callout': b += '<aside class="callout"><b>'+esc(k.get('title','Note'))+'</b><p>'+I(k['x'])+'</p></aside>'
    faq = a.get('faq', [])
    faqhtml = ('<section><h2>Frequently asked questions</h2>'+''.join('<details><summary>'+esc(x['q'])+'</summary><p>'+I(x['a'])+'</p></details>' for x in faq)+'</section>') if faq else ''
    sources = ''.join('<li id="q%d"><a href="%s" rel="noopener">%s</a> · %s%s @@BK%d@@</li>'%(n,esc(s['url']),esc(s['title']),esc(s['publisher']),(' · Checked '+esc(s['accessed'])) if s.get('accessed') else '',n) for n,s in enumerate(a['sources'],1))
    inner = '<article class="en-article"><nav class="p-breadcrumb" aria-label="Breadcrumb"><a href="/en/">English edition</a> / <a href="'+LIST+'">Articles</a></nav><h1>'+esc(a['title'])+'</h1><p class="en-dek">'+esc(a['dek'])+'</p><p class="en-byline">By '+byline+' · <time datetime="'+esc(a['published'])+'">'+dateview(a)+'</time></p><figure>'+img(a)+'<figcaption>'+caption+'</figcaption></figure><section class="p-panel"><h2>Key points</h2><ul>'+''.join('<li>'+I(x)+'</li>' for x in a['key_takeaways'])+'</ul></section>'+b+faqhtml+'<section><h2>Sources</h2><ol>'+sources+'</ol></section><p class="p-source">Editorial work with AI assistance. <a href="/transparenz/" hreflang="de">Editorial disclosure (German)</a>.</p></article>'
    inner = shared.finalize_cites(inner)
    inner = re.sub(r'aria-label="Quelle (\d+) im Quellenverzeichnis"', r'aria-label="Source \1 in the source list"', inner)
    inner = re.sub(r'aria-label="Zurück zur Textstelle (\d+) von Quelle (\d+)"', r'aria-label="Back to reference \1 for source \2"', inner)
    shared.NSRC[0] = 0
    url = BASE+path(a)
    image = {'@type':'ImageObject','url':BASE+public_img(a),'width':1600,'height':900,'caption':h['caption'],'description':h['alt']}
    if h['ai_generated']: image['digitalSourceType'] = 'http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia'
    if credit: image.update(creator={'@type':'Person','name':credit['author']},license=credit['license_url'],acquireLicensePage=credit['source_url'],creditText=shared.credit_text(credit))
    ld = {'@context':SCHEMA,'@type':TYPES[a['type']],'inLanguage':'en','headline':a['title'],'description':a['dek'],'datePublished':a['published'],'dateModified':a['modified'],'author':{'@type':'Person','name':'Philipp Paulik','url':BASE+'/redakteur/philipp-paulik/'},'publisher':shared.ORG,'mainEntityOfPage':url,'image':image,'citation':[s['url'] for s in a['sources']],'keywords':a['tags']}
    graph = [ld]
    if faq: graph.append({'@type':'FAQPage','mainEntity':[{'@type':'Question','name':q['q'],'acceptedAnswer':{'@type':'Answer','text':q['a']}} for q in faq]})
    ld = {'@context':SCHEMA,'@graph':graph}
    meta = ('<meta property="og:type" content="article"><meta property="og:image" content="%s"><meta property="og:image:width" content="1600"><meta property="og:image:height" content="900"><meta property="og:image:alt" content="%s"><meta name="twitter:image" content="%s"><meta name="twitter:image:alt" content="%s"><meta property="article:published_time" content="%s"><meta property="article:modified_time" content="%s"><meta name="twitter:card" content="summary_large_image">' % (image['url'],esc(h['alt']),image['url'],esc(h['alt']),esc(a['published']),esc(a['modified'])))
    return inner, ld, meta


def render(articles, out, write):
    listtitle = 'AI news and articles in English'
    desc = 'Original English-language news and explainers from Intelligenz Welt, with sources.'
    write(LIST,listtitle,desc,'<nav class="p-breadcrumb" aria-label="Breadcrumb"><a href="/en/">English edition</a> / Articles</nav><div class="p-topline">English edition</div><h1>'+listtitle+'</h1><p class="p-lead">'+desc+'</p><p><a class="p-link" href="/en/feed.xml">English RSS feed</a></p>'+cards(articles),{'@context':SCHEMA,'@type':'CollectionPage','name':listtitle,'inLanguage':'en','url':BASE+LIST},None,CSS)
    for a in articles:
        dest = out / ASSET.strip('/'); dest.mkdir(parents=True, exist_ok=True)
        for f in (a['_master'],a['_thumb']):
            if f: shutil.copyfile(f, dest / f.name)
        body, ld, meta = page(a); write(path(a),a['title'],a['dek'],body,ld,None,CSS+meta)


def rss(a):
    url = BASE + path(a)
    return '<item><title>%s</title><link>%s</link><guid isPermaLink="true">%s</guid><description>%s</description><pubDate>%s</pubDate><dc:creator>Philipp Paulik</dc:creator><media:content url="%s" medium="image" type="image/jpeg" width="1600" height="900"/></item>'%(escape(a['title']),url,url,escape(a['dek']),email.utils.format_datetime(a['_published']),BASE+public_img(a))


def sitemap(a):
    return '<url><loc>%s</loc><lastmod>%s</lastmod><image:image><image:loc>%s</image:loc><image:title>%s</image:title><image:caption>%s</image:caption></image:image></url>'%(BASE+path(a),esc(a['modified']),BASE+public_img(a),esc(a['title']),esc(a['hero']['alt']))


def news_sitemap(articles, out, now=None):
    now = now or datetime.now(timezone.utc)
    urls = [a for a in articles if now-timedelta(days=2) <= a['_published'] <= now and a['type'] in ('news','analysis')][:1000]
    xml = '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:news="'+NEWS_NS+'">'
    for a in urls:
        xml += '<url><loc>%s</loc><news:news><news:publication><news:name>Intelligenz Welt</news:name><news:language>en</news:language></news:publication><news:publication_date>%s</news:publication_date><news:title>%s</news:title></news:news></url>'%(BASE+path(a),a['published'],escape(a['title']))
    (out/'en/news-sitemap.xml').write_text(xml+'</urlset>',encoding='utf-8')


if __name__ == "__main__":
    try:
        print("English editorial input valid: %d publishable articles" % len(load(Path(__file__).resolve().parents[1])))
    except ValueError as exc:
        sys.exit(str(exc))
