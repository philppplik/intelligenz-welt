#!/usr/bin/env python3
"""English edition (/en/): translated portraits and separately authored articles.
Usage: python3 tools/en_pilot.py [output-directory]
Runs after tools/portraits.py. Stdlib only. Only German pages that have an English
counterpart get hreflang; nothing is auto-translated and nothing else changes."""
from portrait_data import load_portraits
import sys,json,re,html
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import portraits as P
import en_articles as A
from iw_home_rails import HOME_RAILS_CSS
ROOT=P.ROOT;E=P.E;BASE='https://intelligenz-welt.de'
KIND={'companies':('Companies','unternehmen','companies'),'models':('AI models','ki-modelle','models')}
import datetime
def fdate(iso):
 return datetime.date.fromisoformat(iso).strftime('%B %-d, %Y')
LOGO_EN={'OpenAI-Logo':'OpenAI logo','Anthropic-Logo':'Anthropic logo','Google DeepMind-Logo':'Google DeepMind logo','OpenAI/GPT-Anbietericon, kein eigenes Modelllogo':'OpenAI/GPT vendor icon, not a model-specific logo','Claude-Familienlogo, kein eigenes Opus-5-Logo':'Claude family logo, not a model-specific logo','Claude-Familienlogo, kein eigenes Sonnet-5-Logo':'Claude family logo, not a model-specific logo','Gemini-Familienlogo, kein eigenes Argon-Logo':'Gemini family logo, not a model-specific logo'}
def mark(x):
 lg=x.get('logo')
 if not lg or not lg.get('asset'):return P.portrait_mark(x,True)
 en=dict(x);en['logo']=dict(lg,label=LOGO_EN[lg['label']]);return P.portrait_mark(en,True)
def en_tools():
 links=[('/werkzeuge/lokale-ki-rechner/','Local AI memory calculator','Estimate RAM and VRAM needs. (German)'),
        ('/ki-chat/','AI demos','Try sample tasks in the AI lab. (German)'),
        ('/tools/','AI tools directory','Explore writing, coding and research tools. (German)')]
 return ('<aside class="iw-rail-left iw-en-tools" aria-labelledby="en-tools-title"><div class="iw-rail-panel">'
         '<h2 id="en-tools-title">Try AI tools</h2><div class="p-grid">'+''.join(
         '<a class="p-card" href="%s" hreflang="de"><strong>%s</strong><small>%s</small></a>'%(url,E(title),E(desc))
         for url,title,desc in links)+'</div></div></aside>')


def main(out, now=None, *, strict=True):
 out=Path(out);d=load_portraits();en=json.loads((ROOT/'content/en/pilot.json').read_text())
 articles=A.load(ROOT, now, strict=strict);titles=en['source_titles'];rev=en['reviewed']
 template=(out/'impressum/index.html').read_text()
 i=template.index('</header>')+9
 if template.startswith('<script>',i):i=template.index('</script>',i)+9
 top=template[template.index('<body>'):i];foot=template[template.index('<footer',i):]
 head0=template[:template.index('<body>')].replace('<html lang="de"','<html lang="en"',1)
 def de_path(g,s=''):return '/'+P.KINDS[g][1]+('/'+s if s else '')+'/'
 def en_path(g,s=''):return '/en/'+KIND[g][2]+('/'+s if s else '')+'/'
 def alt(de,e):
  return '<link rel="alternate" hreflang="de" href="%s"><link rel="alternate" hreflang="en" href="%s"><link rel="alternate" hreflang="x-default" href="%s">'%(BASE+de,BASE+e,BASE+de)
 def write(p,title,desc,inner,ld,de_url,extra=''):
  h=re.sub(r'<title>.*?</title>',lambda _: '<title>'+E(title+' | Intelligenz Welt')+'</title>',head0,flags=re.S)
  h=h.replace('<link rel="alternate" type="application/rss+xml" title="Intelligenz Welt" href="/feed.xml">','<link rel="alternate" type="application/rss+xml" title="Intelligenz Welt (English)" href="/en/feed.xml">',1)
  h=re.sub(r'<script type="application/ld\+json">.*?</script>','',h,flags=re.S)
  h=re.sub(r'<meta (?:name="description"|property="og:[^"]*"|name="twitter:[^"]*")[^>]*>','',h)
  h=re.sub(r'<link rel="canonical"[^>]*>','',h)
  ldj=json.dumps(ld,ensure_ascii=False).replace('</','<\\/')
  x='<meta name="description" content="%s"><link rel="canonical" href="%s"><meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s"><meta property="og:locale" content="en_US"><link rel="stylesheet" href="/assets/portraits.css">%s<script type="application/ld+json">%s</script>'%(E(desc),BASE+p,E(title),E(desc),BASE+p,alt(de_url,p) if de_url else '',ldj)
  h=h.replace('</head>',x+extra+'</head>')
  t=out/(p.strip('/')+'/index.html');t.parent.mkdir(parents=True,exist_ok=True)
  rail_class=' iw-rail-home' if p=='/en/' else ''
  t.write_text(h+top+'<main id="main"><div class="w portraits'+rail_class+'">'+inner+'</div></main>'+foot)
 def refs(keys):
  return '<section class="p-panel"><h2>Sources &amp; date</h2><ol class="p-source">'+''.join('<li><a href="%s" rel="noopener">%s</a><br>Checked: %s</li>'%(E(d['sources'][k]['url']),E(titles[k]),fdate(d['sources'][k]['accessed'])) for k in dict.fromkeys(keys))+'</ol><p class="p-source">Editorial summary with AI assistance, translated from the German original and edited under the responsibility of Philipp Paulik. No own performance test. Vendor claims apply to the stated source date.</p></section>'
 pages=[];made=[]
 for g in ('companies','models'):
  for x in d[g]:
   t=en[g].get(x['slug'])
   if not t:continue
   p=en_path(g,x['slug']);label=KIND[g][0]
   keys=list(x['sources']);mk=mark(x)
   note=P.logo_note(x)
   if 'Monogramm' in note or not note:note=''
   else:note='<p class="p-source">%s · <a href="%s">Logo source / rights note</a>. Trademarks belong to their respective owners. Editorial identification only, no partnership with or endorsement by the trademark owner.</p>'%(E(LOGO_EN[x['logo']['label']]),E(P.logo_manifest()[x['logo']['asset']]['source']))
   body='<nav class="p-breadcrumb" aria-label="Breadcrumb"><a href="/en/">English pilot</a> / %s / %s</nav>'%(label,E(x['name']))
   body+=mk+note
   body+='<div class="p-topline">%s · Portrait</div><h1>%s</h1><p class="p-lead">%s</p><p class="p-stand">Sources checked on %s · Editor: Philipp Paulik · <a href="%s" hreflang="de" lang="de">Deutsche Version</a></p>'%(label,E(x['name']),E(t['summary']),fdate(rev),de_path(g,x['slug']))
   if g=='models':
    co=next(c for c in d['companies'] if c['slug']==x['company'])
    if co['slug'] in en['companies']:body+='<p><a class="p-link" href="%s">Developer: %s →</a></p>'%(en_path('companies',co['slug']),E(co['name']))
   body+='<div class="p-layout"><div><section class="p-panel"><h2>In brief</h2><p>%s</p></section>'%E(t['detail'] if g=='models' else t['summary'])
   if g=='models':body+='<section class="p-panel"><h2>Access &amp; use</h2><p>%s</p><p>%s</p></section>'%(E(t['access']),E(t['license']))
   body+='<section class="p-panel"><h2>Limits &amp; how to read this</h2><p>%s</p></section>'%E(t['limits'])
   if g=='companies':
    lm=[m for m in d['models'] if m['company']==x['slug'] and m['slug'] in en['models']]
    if lm:body+='<section class="p-panel"><h2>Models in this pilot</h2><ul>'+''.join('<li><a href="%s">%s</a> · %s</li>'%(en_path('models',m['slug']),E(m['name']),E(en['models'][m['slug']]['summary'])) for m in lm)+'</ul></section>'
   body+='</div><aside><section class="p-panel"><h2>Fact sheet</h2><dl class="p-facts">'
   for f,(lab,val) in zip(x['facts'],t['facts']):
    keys.append(f['source']);body+='<div><dt>%s</dt><dd>%s</dd></div>'%(E(lab),E(val))
   body+='</dl><p class="p-source">Details as given in the primary sources linked below.</p></section>'+refs(keys)+'</aside></div>'
   ld={'@context':'https://schema.org','@type':'Article','inLanguage':'en','headline':x['name']+' at a glance','description':t['summary'],'datePublished':rev,'dateModified':rev,'author':{'@type':'Person','name':'Philipp Paulik'},'citation':[d['sources'][k]['url'] for k in dict.fromkeys(keys)],'mainEntityOfPage':BASE+p,'translationOfWork':BASE+de_path(g,x['slug'])}
   write(p,x['name']+' at a glance',t['summary'],body,ld,de_path(g,x['slug']))
   made.append((g,x,t,p))
   # German counterpart: hreflang + visible link
   df=out/de_path(g,x['slug']).strip('/')/'index.html'
   if df.exists():
    s=df.read_text()
    if 'hreflang="en"' not in s:
     s=s.replace('</head>',alt(de_path(g,x['slug']),p)+'</head>',1)
     s=s.replace('<div class="p-topline">','<p class="p-source"><a href="%s" hreflang="en" lang="en">English version</a></p><div class="p-topline">'%p,1)
     df.write_text(s)
 hub='<h1>AI news, companies and models</h1><p class="p-lead">English articles and a selection of our German AI portraits, with primary sources and clear limits. The rest of the site is in German.</p>'
 hub+=en_tools()+'<section aria-labelledby="en-home-stories"><h2 id="en-home-stories">Articles</h2>'+A.home_articles(articles)+'</section><h2>Company and model portraits</h2>'
 hub+='<div class="p-grid">'+''.join('<article class="p-card">%s<span class="p-type">%s</span><h2><a href="%s">%s</a></h2><p>%s</p><a class="p-link" href="%s">Read the portrait →</a></article>'%(mark(x),KIND[g][0],p,E(x['name']),E(t['summary']),p) for g,x,t,p in made)+'</div>'
 hub+='<p class="p-note">Vendor claims are not independent measurements. Source dates are shown on every page. <a href="/ki-modelle/" hreflang="de" lang="de">All portraits (German)</a> · <a href="/en/feed.xml">RSS feed (English)</a></p>'
 write('/en/','AI news, companies and models','English articles and selected AI portraits from Intelligenz Welt, with primary sources.',hub,{'@context':'https://schema.org','@type':'CollectionPage','inLanguage':'en','name':'AI news, companies and models','url':BASE+'/en/'},None,A.CSS+HOME_RAILS_CSS)
 A.render(articles,out,write)
 # Newsletter page (English). The sign-up form exists in German only, so the page says so.
 news=('<article class="art ed"><h1>The Intelligenz Welt newsletters</h1>'
  '<p>Intelligenz Welt publishes two free newsletters. Both use a confirmation email (double opt-in) and can be cancelled at any time.</p>'
  '<h2>The daily brief (daily)</h2><p>The daily brief sums up the most important AI developments of the day as a PDF to read and share.</p>'
  '<h2>The weekly review (weekly)</h2><p>The weekly review puts the AI week in context: the most important stories, models and debates, by email.</p>'
  '<p><a href="/tagesbericht-anmelden/">Sign up for free</a></p>'
  '<p>The sign-up form is in German. There you choose whether you want the daily brief, the weekly review or both.</p></article>')
 write('/en/newsletter/','Newsletter: the daily brief and the weekly review','Two free newsletters from Intelligenz Welt: the daily brief as a PDF and the weekly review by email. Free, double opt-in, cancel any time.',news,{'@context':'https://schema.org','@type':'WebPage','inLanguage':'en','name':'Newsletter','url':BASE+'/en/newsletter/'},'/newsletter/')

 # Own sitemap + feed for /en/ (plan: one sitemap and one feed per language).
 import email.utils as _eu
 (out/'en').mkdir(exist_ok=True)
 urls=['/en/','/en/newsletter/',A.LIST]+[p for *_,p in made]
 (out/'en/sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="'+A.IMAGE_NS+'">'+''.join('<url><loc>%s%s</loc>%s</url>'%(BASE,u,'' if u in ('/en/',A.LIST) else '<lastmod>'+rev+'</lastmod>') for u in urls)+''.join(A.sitemap(a) for a in articles)+'</urlset>')
 revdt=datetime.datetime.fromisoformat(rev+'T09:00:00+01:00')
 items=''.join('<item><title>%s</title><link>%s</link><guid>%s</guid><description>%s</description><pubDate>%s</pubDate><author>Philipp Paulik</author></item>'%(E(x['name']+' at a glance'),BASE+p,BASE+p,E(t['summary']+' Sources: '+', '.join(dict.fromkeys(d['sources'][k]['url'] for k in x['sources'] if k in d['sources']))),_eu.format_datetime(revdt)) for g,x,t,p in made)
 (out/'en/feed.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:media="http://search.yahoo.com/mrss/"><channel><title>Intelligenz Welt (English)</title><link>%s/en/</link><atom:link href="%s/en/feed.xml" rel="self" type="application/rss+xml"/><description>English-language AI articles and selected company and model portraits.</description><language>en</language>%s%s</channel></rss>'%(BASE,BASE,''.join(A.rss(a) for a in articles[:60]),items))
 A.news_sitemap(articles,out,now)
 # Keep /en/ URLs out of the German sitemap; register the English one in robots.txt.
 sp=out/'sitemap.xml'
 if sp.exists():
  t=sp.read_text();t=re.sub(r'<url>\s*<loc>'+re.escape(BASE)+r'/en/.*?</url>','',t,flags=re.S);sp.write_text(t)
 rb=out/'robots.txt'
 if rb.exists():
  r=rb.read_text()
  if '/en/sitemap.xml' not in r:rb.write_text(r.rstrip('\n')+'\nSitemap: %s/en/sitemap.xml\n'%BASE)
 # llms.txt: index the English pages too (appended once, articles.py regenerates the file each build).
 lp=out/'llms.txt'
 if lp.exists():
  s=lp.read_text()
  if '## English pilot' not in s:
   s=s.rstrip('\n')+'\n\n## English pilot\n\n- [English pilot hub](%s/en/): curated English editions of selected AI portraits\n- [English RSS feed](%s/en/feed.xml): updates to the English pages\n'%(BASE,BASE)
   for g,x,t,p in made:
    s+='- [%s](%s%s): %s\n'%(x['name'].replace('[','(').replace(']',')'),BASE,p,t['summary'].replace('\n',' '))
   lp.write_text(s)
 print('en pilot: %d pages + hub'%len(made))
if __name__=='__main__':main(sys.argv[1], strict=False)
