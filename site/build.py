import json,os,re,shutil,sys
from common import *
SRC_ICON_DIR='source-icons'
OUT='out'; shutil.rmtree(OUT,ignore_errors=True); os.makedirs(OUT+'/artikel'); os.makedirs(OUT+'/news')
BASE='https://intelligenz-welt.de'
NOW=datetime.datetime.now().astimezone()
ai=json.load(open('../data/ai_archive.json')); models=[m for m in json.load(open('../data/models.json')) if not re.search('uncensored|nsfw|abliterat',m['id'],re.I)]
import sys
sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parent.parent/'tools'))
from licensed_news import archive_body as licensed_archive_body, collect, merge_current, valid as licensed_valid, detail_path as licensed_path, body as licensed_body, noindex as licensed_noindex, write_css
licensed=collect('..','iw')
ai=merge_current(ai,licensed)

ART=[]  # legacy Briefing/Analyse essays removed; their URLs are redirect stubs (see end of file)
arts=[]
for slug,cat,date in ART:
    s=open('src/artikel_%s.html'%slug).read()
    title=strip(re.search(r'<h1[^>]*>(.*?)</h1>',s,re.S).group(1))
    m=re.search(r'<article>(.*?)</article>',s,re.S)
    inner=m.group(1) if m else ''
    ll=re.search(r'class="lead-text">(.*?)</div>',s,re.S)
    body=[(t,strip(x)) for t,x in re.findall(r'<(h2|h3|p|blockquote)[^>]*>(.*?)</\1>',inner,re.S) if strip(x)]
    if ll: body.insert(0,('p',strip(ll.group(1))))
    lead=body[0][1] if body else ''
    arts.append(dict(slug=slug,cat=cat,date=date,title=title,body=body,lead=lead[:200]))
    print(slug,len(body),title[:60])
CSS='''
:root{--bg:#fff;--fg:#0f172a;--mut:#64748b;--line:#e2e8f0;--ac:#1d6bc0;--acd:#093A6A;--soft:#f1f5f9;--dark:#0b1220}
.menu{display:flex;align-items:center;gap:28px}.burger{display:none}.sic{display:inline-flex;align-items:center;justify-content:center;width:38px;height:38px;border:1px solid var(--line);border-radius:8px;color:var(--mut);flex:none}.sic:hover{color:var(--ac);border-color:var(--ac)}.sic svg{display:block}.sic:focus-visible{outline:2px solid var(--ac);outline-offset:2px}@media(min-width:801px){.menu a.l[href="/suche/"]{display:none}}.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0,0,0,0)}
.lead{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:28px;margin:28px 0 8px}.lead-main{display:block}.lead-main img,.th img{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;border-radius:12px;background:var(--soft)}.lead-main h2{font-size:34px;line-height:1.15;letter-spacing:-.025em;margin:12px 0 10px}.lead-main p{font-size:17px;color:var(--mut);margin:0 0 10px}.lead-main:hover h2{color:var(--ac)}
.lead-side{display:flex;flex-direction:column;gap:0}.lead-side a{display:grid;grid-template-columns:104px minmax(0,1fr);gap:14px;padding:14px 0;border-bottom:1px solid var(--line)}.lead-side a:first-child{padding-top:0}.lead-side a:last-child{border-bottom:0}.lead-side img{width:104px;height:70px;object-fit:cover;border-radius:8px;display:block}.lead-side h3{font-size:16px;line-height:1.3;margin:4px 0 4px;letter-spacing:-.01em}.lead-side a:hover h3{color:var(--ac)}
.tgrid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px}.th{display:block}.th h3{font-size:18px;line-height:1.3;margin:10px 0 6px;letter-spacing:-.01em}.th:hover h3{color:var(--ac)}.th .meta{margin-top:6px}.hupd{font-size:13px;color:var(--mut);margin:6px 0 0}
@media(max-width:800px){.lead{grid-template-columns:1fr;gap:18px;margin-top:16px}.lead-main h2{font-size:26px}.lead-main p{font-size:16px}.tgrid{grid-template-columns:1fr;gap:20px}.lead-side a{grid-template-columns:96px minmax(0,1fr)}.lead-side img{width:96px;height:64px}}
*{box-sizing:border-box}body{margin:0;font:16px/1.6 Inter,system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:var(--fg);background:var(--bg)}
a{color:inherit;text-decoration:none}a:hover{color:var(--ac)}
.radar-portrait-link,.vz .bn a.radar-portrait-link{color:var(--ac);text-decoration:underline;text-underline-offset:.15em}
.w{max-width:1180px;margin:0 auto;padding:0 20px}
header{border-bottom:1px solid var(--line);position:sticky;top:0;background:rgba(255,255,255,.94);backdrop-filter:blur(8px);z-index:9}
.nav{display:flex;align-items:center;gap:28px;height:60px}.logo{white-space:nowrap;flex:none;font-weight:800;font-size:19px;letter-spacing:-.02em;display:inline-flex;align-items:center;gap:9px}.logo img{display:block;width:30px;height:30px}.logo b{color:var(--ac)}
.nav a.l{font-size:14px;color:var(--mut);font-weight:500}.nav a.l:hover,.nav a.act{color:var(--fg)}.sp{flex:1}
.btn{background:var(--fg);color:#fff;padding:8px 16px;border-radius:8px;font-size:14px;font-weight:600}.btn:hover{background:var(--ac);color:#fff}
.hero{padding:56px 0 32px}.hero h1{font-size:44px;line-height:1.1;letter-spacing:-.03em;margin:0 0 14px;max-width:760px}.hero p{color:var(--mut);font-size:18px;max-width:640px;margin:0}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:28px 0}.stat{border:1px solid var(--line);border-radius:12px;padding:16px}.stat b{display:block;font-size:26px;letter-spacing:-.02em}.stat span{font-size:13px;color:var(--mut)}
h2.sec{font-size:22px;letter-spacing:-.02em;margin:40px 0 16px;display:flex;justify-content:space-between;align-items:baseline}h2.sec a{font-size:14px;color:var(--ac);font-weight:600}
.grid{display:grid;grid-template-columns:2fr 1fr;gap:32px}
.card{border:1px solid var(--line);border-radius:14px;padding:22px;background:#fff;transition:.15s}.card:hover{border-color:var(--ac);box-shadow:0 6px 24px rgba(29,107,192,.12)}
.tag{display:inline-block;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.06em;color:var(--acd);background:#e3effb;padding:2px 8px;border-radius:99px}
.cardi{padding:0;overflow:hidden}.cardi img{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;background:var(--soft)}.cardi .cb{padding:16px 22px 22px}.cards{display:grid;grid-template-columns:repeat(2,1fr);gap:16px}.card h3{margin:10px 0 6px;font-size:18px;line-height:1.3;letter-spacing:-.01em}.card p{margin:0;color:var(--mut);font-size:14px}.meta{font-size:12px;color:var(--mut);margin-top:10px}
.feed{list-style:none;margin:0;padding:0}.feed li{padding:14px 0;border-bottom:1px solid var(--line)}.feed a{font-weight:600;font-size:15px;line-height:1.4;display:block}.feed .m{font-size:12px;color:var(--mut);margin-top:4px}
@media(min-width:801px){.feed.news-archive-feed{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));column-gap:28px}.news-archive-feed li{min-width:0;display:flex;flex-direction:column;justify-content:space-between;gap:6px;overflow-wrap:anywhere}}
@media(min-width:1200px){.feed.news-archive-feed{grid-template-columns:repeat(3,minmax(0,1fr))}}
table{width:100%;border-collapse:collapse;font-size:14px}th{text-align:left;color:var(--mut);font-weight:600;font-size:12px;text-transform:uppercase;letter-spacing:.05em;padding:10px;border-bottom:1px solid var(--line)}td{padding:11px 10px;border-bottom:1px solid var(--line)}tr:hover td{background:var(--soft)}
.bar{height:6px;border-radius:3px;background:#e3effb;min-width:40px}.bar i{display:block;height:100%;background:var(--ac);border-radius:3px}
.art{max-width:720px;margin:0 auto;padding:40px 20px}.art h1{font-size:38px;line-height:1.15;letter-spacing:-.03em}.art p{font-size:18px;line-height:1.75}.art h2{margin-top:36px;letter-spacing:-.02em}.art blockquote{margin:26px 0;padding:16px 20px 15px;border:0;border-left:3px solid var(--ac);border-radius:0 10px 10px 0;background:var(--soft);color:var(--fg);font-style:italic;font-size:1.05rem;line-height:1.6}.art blockquote p{margin:0}.art blockquote cite.qsrc{display:block;margin-top:11px;font-style:normal;font-size:.88rem;line-height:1.4;color:var(--mut)}.art blockquote cite.qsrc a{color:var(--mut)}.art blockquote footer{background:none;margin:0;padding:0;font-style:normal;font-size:.88rem;line-height:1.4;color:var(--mut)}
@media(max-width:800px){.nav{height:auto;min-height:56px;flex-wrap:wrap;gap:0 12px;padding:8px 20px}.logo{flex:none;white-space:nowrap;font-size:18px}.logo img{width:28px;height:28px}.btn{padding:6px 12px;font-size:13px}.burger{display:inline-flex;flex-direction:column;justify-content:center;gap:4px;width:40px;height:40px;padding:0 9px;border:1px solid var(--line);border-radius:8px;background:#fff;cursor:pointer}.burger span{display:block;height:2px;background:var(--fg);border-radius:2px}.menu{order:5;flex-basis:100%;flex-direction:column;align-items:stretch;gap:0;border-top:1px solid var(--line);margin:8px -20px 0;padding:2px 20px 8px;background:#fff}.menu a.l{padding:13px 0;font-size:16px;border-bottom:1px solid var(--line)}.menu a.l:last-child{border-bottom:0}.js .menu{display:none}.js .menu.open{display:flex}}
footer{background:var(--dark);color:#94a3b8;margin-top:80px;padding:44px 0;font-size:14px}footer a{color:#cbd5e1}footer a:hover{color:#fff}footer .c{display:flex;gap:48px;flex-wrap:wrap}footer h4{color:#fff;margin:0 0 10px;font-size:13px;text-transform:uppercase;letter-spacing:.06em}footer a{display:block;margin:6px 0}
.upd{font-size:13px;color:var(--mut)}.dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:#22c55e;margin-right:6px}
.xr{display:none}
@media(min-width:801px){
.grid:has([data-ad-slot=skyscraper][data-ad-state=shown]) .xr{display:table-row}
.grid>aside:has([data-ad-slot=skyscraper][data-ad-state=shown]){display:flex;flex-direction:column}
.grid>aside:has([data-ad-slot=skyscraper][data-ad-state=shown]) .xf{display:none}
.grid>aside:has([data-ad-slot=skyscraper][data-ad-state=shown]) .adrail{flex:1 1 auto;margin-top:16px}
.adrail-in{position:sticky;top:84px}
}
@media(max-width:800px){.grid>*,.cards>*{min-width:0}.tw{overflow-x:auto}body{overflow-x:hidden}.grid,.cards{grid-template-columns:1fr}.stats{grid-template-columns:repeat(2,1fr)}.hero h1{font-size:32px}.nav{gap:14px;overflow-x:auto}.nav a.l{white-space:nowrap}.art h1{font-size:28px}table{font-size:12px}}
.sform{display:flex;gap:10px;margin:4px 0 6px}.sform input{flex:1;min-width:0;font:16px Inter,system-ui,sans-serif;color:var(--fg);padding:12px 16px;border:1px solid var(--line);border-radius:10px;min-height:48px;background:#fff}.sform input:focus{outline:2px solid var(--ac);outline-offset:1px;border-color:var(--ac)}.schips{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 0}.schip{display:inline-flex;align-items:center;gap:7px;font:inherit;font-size:13px;font-weight:600;color:var(--mut);background:#fff;border:1px solid var(--line);border-radius:999px;padding:7px 13px;min-height:38px;cursor:pointer}.schip:hover{border-color:var(--ac);color:var(--ac)}.schip[aria-pressed=true]{background:var(--fg);border-color:var(--fg);color:#fff}.schip span{font-size:12px;font-weight:500;opacity:.72}.sstatus{font-size:14px;color:var(--mut);margin:16px 0 0;min-height:22px}.sstatus .slink{font:inherit;color:var(--ac);background:none;border:0;padding:0;cursor:pointer;text-decoration:underline;text-underline-offset:.18em}.sresults{list-style:none;margin:14px 0 0;padding:0;display:grid;gap:12px}.sresults li{min-width:0}.scard{display:grid;grid-template-columns:auto minmax(0,1fr);gap:14px;align-items:start;padding:15px 17px;border:1px solid var(--line);border-radius:14px;background:#fff;transition:.15s}.scard:hover{border-color:var(--ac);box-shadow:0 6px 24px rgba(29,107,192,.12)}.sico{position:relative;display:flex;align-items:center;justify-content:center;width:70px;height:44px;border-radius:10px;background:var(--soft);overflow:hidden;flex:none}.sico img{position:absolute;inset:0;margin:auto;display:block;width:60px;height:34px;object-fit:contain;background:var(--soft)}.sico .sini{font-weight:800;font-size:14px;color:var(--acd);letter-spacing:.02em}.sico.mono{background:#e3effb;color:var(--acd);font-weight:800;font-size:15px}.sbody{min-width:0;display:block}.sbadge{display:inline-block;font-size:11px;font-weight:700;letter-spacing:.05em;text-transform:uppercase;color:var(--acd);background:#e3effb;border-radius:99px;padding:2px 8px}.sbadge.b-unternehmen{background:#eaf3ec;color:#1d5c2e}.sbadge.b-news{background:#f4efe6;color:#6b4a12}.sbadge.b-tool{background:#efe9fb;color:#452b8a}.sbadge.b-wissen{background:#e6f4f1;color:#0f5348}.scard .stt{display:block;font-weight:700;font-size:17px;line-height:1.3;letter-spacing:-.01em;margin:7px 0 0}.scard .sd{display:block;color:var(--mut);font-size:14px;line-height:1.55;margin-top:5px}.scard .sm{display:block;font-size:12px;color:var(--mut);margin-top:7px}@media(max-width:800px){.sform{flex-direction:column}.sform .btn{align-self:flex-start}.schip{font-size:12px;padding:6px 11px;min-height:34px}.scard{gap:11px;padding:13px}.sico{width:60px;height:38px}.sico img{width:50px;height:28px}.scard .stt{font-size:16px}}
'''
CSS += '@media(max-width:800px){.nav{gap:8px;overflow:visible}.nav>.sic{width:40px;height:40px}.nav>.sp{min-width:0}.menu{order:5}}'
CSS+='.feed .m{display:flex;align-items:center;gap:8px}.si{flex:none;width:20px;height:20px;border-radius:5px;display:block;background:#fff;object-fit:contain}.si.mono{display:inline-flex;align-items:center;justify-content:center;font-size:10px;font-weight:800;letter-spacing:.02em;color:hsl(var(--h) 55% 28%);background:hsl(var(--h) 70% 92%)}'
os.makedirs(OUT+'/assets/source-icons',exist_ok=True)
for f in os.listdir(SRC_ICON_DIR):
    if f.endswith('.png'): shutil.copy(os.path.join(SRC_ICON_DIR,f),OUT+'/assets/source-icons/'+f)
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tools'))
import report_visuals as RV
RV.load_logos(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
CSS+=RV.CSS_COMMON+RV.CSS_WEB
CSS+='\n/* Deutsche Silbentrennung (html lang=de): nur Fliesstext, nie Ueberschriften, Zitate, Code, Navigation */\np,li,dd,figcaption,td,h1,h2,h3,h4,h5,h6{-webkit-hyphens:auto;hyphens:auto;hyphenate-limit-chars:7 3 3;hyphenate-limit-lines:2;overflow-wrap:break-word}\nblockquote,blockquote p,pre,code,kbd,samp,a.btn,button,nav,nav *,.nav *,.menu *,.crumbs,.crumbs *,.tags,.tags *,.chip,.badge,th{-webkit-hyphens:manual;hyphens:manual}\n'
CSS+='\n/* Zitierhinweis und Daten-Download (AEO): Quelle nennen, Daten maschinenlesbar anbieten */\n.iwl-cite{border:1px solid var(--line);border-radius:14px;padding:20px 22px;margin:32px 0 8px;background:var(--soft)}\n.iwl-cite h2{margin:0 0 8px;font-size:19px;letter-spacing:-.01em}\n.iwl-cite p{margin:8px 0;font-size:15px;line-height:1.6;color:var(--mut)}\n.iwl-cite .iwl-cite-sample{color:var(--fg);border-left:3px solid var(--ac);padding-left:12px}\n.iwl-cite a{text-decoration:underline;text-underline-offset:2px}\n'
open(OUT+'/style.css','w').write(CSS)
# A versioned IW-only asset, inherited by every route made from the site shell.
from pathlib import Path
_fluid_css = (Path(__file__).resolve().parents[1] / 'tools' / 'iw_fluid_layout.css').read_bytes()
_fluid_asset = 'iw-fluid-layout-' + hashlib.sha256(_fluid_css).hexdigest()[:12] + '.css'
(Path(OUT) / 'assets' / _fluid_asset).write_bytes(_fluid_css)
NAVL=[('/news/','KI-News'),('/modelle/','Modell-Radar'),('/suche/','Suche'),('/ueber-uns/','Über uns')]
def page(path,title,desc,body,ld=None,typ='website',og=None,act='',robots='index,follow,max-image-preview:large'):
    url=BASE+path
    nav=''.join('<a class="l%s" href="%s">%s</a>'%(' act' if act==h else '',h,t) for h,t in NAVL)
    ldj=''
    if ld: ldj='<script type="application/ld+json">%s</script>'%json.dumps(ld,ensure_ascii=False)
    h='''<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s</title><meta name="description" content="%s"><link rel="canonical" href="%s"><meta name="robots" content="%s">
<meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s"><meta property="og:type" content="%s"><meta property="og:site_name" content="Intelligenz Welt"><meta property="og:locale" content="de_DE"><meta name="twitter:card" content="summary_large_image">
<link rel="alternate" type="application/rss+xml" title="Intelligenz Welt" href="/feed.xml"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon.ico" sizes="16x16 32x32 48x48"><link rel="icon" type="image/png" sizes="48x48" href="/assets/branding/favicon-48.png"><link rel="icon" type="image/png" sizes="192x192" href="/assets/branding/logo-192.png"><link rel="icon" type="image/png" sizes="32x32" href="/assets/branding/favicon-32.png"><link rel="icon" type="image/png" sizes="16x16" href="/assets/branding/favicon-16.png"><link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png"><link rel="stylesheet" href="/style.css">%s</head><body>
<header><div class="w nav"><a class="logo" href="/"><img src="/assets/branding/logo.svg" alt="" width="30" height="30"><span>Intelligenz<b>Welt</b></span></a><nav class="menu" id="menu" aria-label="Hauptnavigation">%s</nav><span class="sp"></span><a class="sic" href="/suche/" aria-label="Suche" title="Suche"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true" focusable="false"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.8-3.8"/></svg></a><button type="button" class="burger" aria-label="Menü" aria-expanded="false" aria-controls="menu"><span></span><span></span><span></span></button></div></header><script>document.documentElement.classList.add("js");(function(){var b=document.querySelector(".burger"),m=document.getElementById("menu");if(!b)return;b.addEventListener("click",function(){var o=m.classList.toggle("open");b.setAttribute("aria-expanded",o?"true":"false");b.setAttribute("aria-label",o?"Menü schließen":"Menü")});document.addEventListener("keydown",function(e){if(e.key==="Escape"&&m.classList.contains("open")){m.classList.remove("open");b.setAttribute("aria-expanded","false");b.setAttribute("aria-label","Menü");b.focus()}})})()</script>
%s
<footer><div class="w c"><div><b style="color:#fff;font-size:17px">Intelligenz Welt</b><p style="max-width:300px">KI-News, Modell-Radar und Artikel auf Deutsch. News werden automatisch aus öffentlichen RSS-Feeds und APIs aggregiert.</p></div><div><h4>Magazin</h4><a href="/news/">KI-News</a><a href="/modelle/">Modell-Radar</a><a href="/feed.xml">RSS-Feed</a></div><div><h4>Rechtliches</h4><a href="/impressum/">Impressum</a><a href="/datenschutz/">Datenschutz</a><a href="/kontakt/">Kontakt</a></div></div><div class="w" style="margin-top:24px">© %d Intelligenz Welt</div></footer></body></html>'''%(esc(title),esc(desc),url,robots,esc(title),esc(desc),url,typ,ldj,nav,body,NOW.year)
    h = h.replace('</head>', '<link rel="stylesheet" href="/assets/'+_fluid_asset+'"></head>', 1)
    if path == '/news/':
        style_version = hashlib.sha256(CSS.encode('utf-8')).hexdigest()[:12]
        h = h.replace('href="/style.css"', 'href="/style.css?v='+style_version+'"', 1)
    p=OUT+path+('index.html' if path.endswith('/') else '')
    os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w').write(h)
    return url
urls=[]

def src_slug(name):
    return re.sub(r'[^a-z0-9]+','-',(name or '').lower()).strip('-')
def src_mark(name):
    """Local source icon (no hotlinks) or a monogram fallback."""
    slug=src_slug(name)
    if slug and os.path.isfile(os.path.join(SRC_ICON_DIR,slug+'.png')):
        return '<img class="si" src="/assets/source-icons/%s.png" width="20" height="20" alt="%s" loading="lazy" decoding="async">'%(slug,esc(name))
    words=[w for w in re.split(r'\s+',(name or '').strip()) if w]
    mono=(''.join(w[0] for w in words[:2]) or '?').upper()
    hue=int(hashlib.sha256(slug.encode()).hexdigest()[:4],16)%360
    return '<span class="si mono" style="--h:%d" aria-hidden="true">%s</span>'%(hue,esc(mono))
def newsli(items,n,archive=False):
    classes = "feed news-archive-feed" if archive else "feed"
    return '<ul class="%s">'%classes+''.join('<li><a href="%s" rel="noopener nofollow" target="_blank">%s</a><div class="m">%s<span>%s \u00b7 %s</span></div></li>'%(esc(licensed_path(i) if licensed_valid(i,'iw') else i['url']),esc(i['title']),src_mark(i['src']),esc(i['src']),fmtd(i['ts'])) for i in items[:n])+'</ul>'
def artcards(l):
    return '<div class="cards">'+''.join('<a class="card" href="/artikel/%s/"><span class="tag">%s</span><h3>%s</h3><p>%s…</p><div class="meta">%s · %d Min. Lesezeit</div></a>'%(a['slug'],a['cat'],esc(a['title']),esc(a['lead'][:150]),datetime.datetime.fromisoformat(a['date']).strftime('%d.%m.%Y'),max(3,sum(len(x) for _,x in a['body'])//900)) for a in l)+'</div>'
mx=max([m['likes'] for m in models] or [1])
from portrait_data import load_portraits
from radar_portraits import model_label, portrait_links
radar_links = portrait_links(load_portraits())


def mtable(n, portraits=None):
    def label(m):
        if portraits is not None:
            return model_label(m['id'], m['id'], portraits)
        return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (esc(m['url']), esc(m['id']))
    return '<div class="tw"><table class="iw-radar-table"><thead><tr><th scope="col">#</th><th scope="col">Modell</th><th scope="col">Aufgabe</th><th scope="col">Likes</th><th scope="col">Downloads</th></tr></thead><tbody>'+''.join('<tr><td>%d</td><td><b>%s</b></td><td>%s</td><td>%s<div class="bar"><i style="width:%d%%"></i></div></td><td>%s</td></tr>'%(i+1,label(m),esc(m['tag'] or '–'),f"{m['likes']:,}".replace(',','.'),m['likes']*100//mx,f"{m['dl']:,}".replace(',','.')) for i,m in enumerate(models[:n]))+'</tbody></table></div>'
upd='<span class="upd"><span class="dot"></span>Aktualisiert %s · automatisch aus %d Quellen</span>'%(NOW.strftime('%d.%m.%Y %H:%M'),len({i['src'] for i in ai}))
def home_table():
    parts=mtable(16).split('<tr><td>')
    return parts[0]+''.join(('<tr class="xr"><td>' if k>=9 else '<tr><td>')+x for k,x in enumerate(parts[1:],1))
def home_feed():
    parts=newsli(ai,14).split('<li>')
    return parts[0]+''.join(('<li class="xf">' if k>=7 else '<li>')+x for k,x in enumerate(parts[1:],1))
home='''<div class="w iw-rail-home"><div class="hero"><h1>Was in der KI-Welt gerade wirklich zählt.</h1><p>Aktuelle News zu LLMs, Agenten und Modellen, ein Live-Radar der meistdiskutierten Open-Source-Modelle und Artikel, die einordnen statt aufzuregen.</p><p style="margin-top:12px">%s</p></div>
<div class="stats"><div class="stat"><b>%d</b><span>News im Archiv</span></div><div class="stat"><b>%d</b><span>Quellen live</span></div><div class="stat"><b>%d</b><span>Trendende Modelle</span></div></div>
<div class="grid"><div><h2 class="sec">Modell-Radar: Trending auf Hugging Face <a href="/modelle/">Mehr →</a></h2>%s</div>
<aside><h2 class="sec" style="margin-top:0">KI-Pulse <a href="/news/">Archiv →</a></h2>%s</aside></div></div>'''%(upd,len(ai),len({i['src'] for i in ai}),len(models),home_table(),home_feed())
from iw_entity import homepage_schema, organization
urls.append(page('/','Intelligenz Welt: KI-News, Modell-Radar und Artikel','Intelligenz Welt (intelligenz-welt.de), deutschsprachiges KI-Magazin: KI- und LLM-News, Modell-Radar und Artikel zu Agenten, Modellen und Strategie.',home,homepage_schema('philipp.l.paulik@gmail.com')))
urls.append(page('/news/','KI-News: Das Archiv | Intelligenz Welt','Aktuelle Nachrichten zu KI, LLMs und Agenten aus The Decoder, The Verge, TechCrunch, Hugging Face, Hacker News und heise. Automatisch aktualisiert.','<div class="w"><div class="hero"><h1>KI-News</h1><p>%s</p></div>%s%s</div>'%(upd,RV.web_news(ai,models,NOW),newsli(ai,300,archive=True)),act='/news/'))
import csv as _csv
def radar_data():
    rows=[{'rang':i+1,'modell':m['id'],'url':m['url'],'aufgabe':m['tag'] or '','likes':m['likes'],'downloads':m['dl'],'stand':NOW.strftime('%Y-%m-%d')} for i,m in enumerate(models[:20])]
    (Path(OUT)/'assets').mkdir(parents=True,exist_ok=True)
    with open(OUT+'/assets/modell-radar.csv','w',newline='',encoding='utf-8') as f:
        w=_csv.writer(f,delimiter=';');w.writerow(['rang','modell','huggingface_url','aufgabe','likes','downloads','stand']);w.writerows([[r['rang'],r['modell'],r['url'],r['aufgabe'],r['likes'],r['downloads'],r['stand']] for r in rows])
    json.dump({'titel':'Modell-Radar: Trending LLMs','herausgeber':'Intelligenz Welt','url':BASE+'/modelle/','stand':NOW.strftime('%Y-%m-%dT%H:%M:%S%z'),'quelle':'https://huggingface.co/models?sort=trending','hinweis':'Likes und Downloads sind Momentaufnahmen der Hugging-Face-Modell-API.','modelle':rows},open(OUT+'/assets/modell-radar.json','w'),ensure_ascii=False,indent=1)
    cite='Intelligenz Welt: „Modell-Radar: Trending LLMs“, Stand %s, %s/modelle/'%(NOW.strftime('%d.%m.%Y %H:%M'),BASE)
    return ('<section class="iwl-cite" aria-labelledby="iwl-cite-h"><h2 id="iwl-cite-h">Diese Daten zitieren</h2>'
      '<p>Die Tabelle oben gibt es als CSV und JSON, mit Stand, Quelle und Aufgabenbereich. Wer sie verwendet, nennt Intelligenz Welt als Quelle.</p>'
      '<p class="iwl-cite-sample">%s</p>'
      '<p><a href="/assets/modell-radar.csv" download>CSV herunterladen</a> · <a href="/assets/modell-radar.json" download>JSON</a> · <a href="/api/">API für Partner</a></p>'
      '<p>Rohdaten: Hugging Face (Trending), abgerufen über die öffentliche Modell-API. Likes und Downloads sind Momentaufnahmen, keine Qualitätsaussage.</p></section>')%esc(cite)

urls.append(page('/modelle/','Modell-Radar: Trending LLMs | Intelligenz Welt','Die aktuell meistbeachteten Modelle auf Hugging Face, täglich aktualisiert: Likes, Downloads und Aufgabenbereich.','<div class="w"><div class="hero"><h1>Modell-Radar</h1><p>Die 20 am stärksten trendenden Modelle auf Hugging Face.</p></div>%s<p>Verlinkte Namen öffnen das passende Porträt. Modelle ohne eigenes Porträt bleiben ohne Link. <a class="radar-portrait-link" href="/ki-modelle/">Alle Modellporträts ansehen</a>.</p>%s%s</div>'%(RV.web_models(ai,models,NOW,radar_links),mtable(20,radar_links),radar_data()),act='/modelle/'))
SUCHE_BODY = '''<div class="w"><div class="hero"><h1>Suche</h1><p>Alles auf Intelligenz Welt durchsuchen: Artikel, KI-News, Modell- und Unternehmens-Portr\u00e4ts, Tools und Ratgeber. Die Suche l\u00e4uft lokal in deinem Browser, ohne Tracking.</p></div>
<form class="sform" role="search" action="/suche/" method="get"><label class="sr" for="sq">Suchbegriff</label><input id="sq" name="q" type="search" placeholder="z. B. Claude, Bildgenerierung, OpenAI, Agenten \u2026" autocomplete="off"><button class="btn" type="submit">Suchen</button></form>
<div id="schips" class="schips" role="group" aria-label="Nach Inhaltstyp filtern" hidden></div>
<p id="sstatus" class="sstatus" role="status"></p><ul id="sresults" class="sresults"></ul>
<noscript><p>F\u00fcr die Suche wird JavaScript ben\u00f6tigt. Alle Artikel findest du auch in der <a href="/artikel/" style="text-decoration:underline">Artikel\u00fcbersicht</a>.</p></noscript></div>
<script>''' + open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tools','search.js'),encoding='utf-8').read() + '''</script>'''
page('/suche/','Suche | Intelligenz Welt','Alles auf Intelligenz Welt durchsuchen: Artikel, KI-News, Modell- und Unternehmens-Portr\u00e4ts, Tools und Ratgeber.',SUCHE_BODY,act='/suche/',robots='noindex,follow')
for a in arts:
    b=''.join('<%s>%s</%s>'%({'h3':'h2'}.get(t,t),esc(x),{'h3':'h2'}.get(t,t)) for t,x in a['body'])
    ld={'@context':'https://schema.org','@type':'Article' if a['cat']=='Analyse' else 'NewsArticle','headline':a['title'][:110],'datePublished':a['date']+'T09:00:00+01:00','dateModified':a['date']+'T09:00:00+01:00','author':{'@type':'Person','name':'Philipp Paulik','url':BASE+'/ueber-uns/'},'publisher':organization(),'mainEntityOfPage':BASE+'/artikel/%s/'%a['slug'],'inLanguage':'de-DE','description':a['lead']}
    urls.append(page('/artikel/%s/'%a['slug'],a['title']+' | Intelligenz Welt',a['lead'][:155],'<article class="art"><span class="tag">%s</span><h1>%s</h1><div class="meta">Philipp Paulik · %s</div>%s</article>'%(a['cat'],esc(a['title']),datetime.datetime.fromisoformat(a['date']).strftime('%d.%m.%Y'),b),ld,'article'))
urls.append(page('/ueber-uns/','Über uns | Intelligenz Welt','Intelligenz Welt (intelligenz-welt.de), deutschsprachiges KI-Magazin von Philipp Paulik.','<article class="art"><h1>Über Intelligenz Welt</h1><p>Intelligenz Welt (intelligenz-welt.de), deutschsprachiges KI-Magazin. Intelligenz Welt ordnet die Entwicklung rund um künstliche Intelligenz ein: Modelle, Agenten, Sicherheit und die Frage, was das für Arbeit und Gesellschaft bedeutet.</p><p>Die Nachrichtenübersicht entsteht automatisch aus öffentlichen RSS-Feeds und APIs. Die Artikel sind redaktionell verfasst von Philipp Paulik.</p></article>',act='/ueber-uns/'))
urls.append(page('/newsletter/','Newsletter von Intelligenz Welt: Tagesausgabe und Wochenrückblick | Intelligenz Welt','Die Newsletter von Intelligenz Welt: die tägliche Tagesausgabe als PDF und der wöchentliche Wochenrückblick per E-Mail. Kostenlos, Double-Opt-In, jederzeit abbestellbar.','<article class="art ed"><h1>Die Newsletter von Intelligenz Welt</h1><p>Intelligenz Welt bietet zwei kostenlose E-Mail-Angebote. Beide laufen über eine Bestätigungsmail (Double-Opt-In) und sind jederzeit abbestellbar.</p><h2>Tagesausgabe (täglich)</h2><p>Die Tagesausgabe fasst die wichtigsten KI-Entwicklungen des Tages zusammen, als PDF zum Lesen und Teilen.</p><h2>Wochenrückblick (wöchentlich)</h2><p>Der Wochenrückblick ordnet die KI-Woche ein: die wichtigsten Meldungen, Modelle und Debatten im Überblick, per E-Mail.</p><p><a href="/tagesbericht-anmelden/">Kostenlos anmelden</a></p><p>Auf der Anmeldeseite wählst du, ob du die Tagesausgabe, den Wochenrückblick oder beides erhalten möchtest.</p></article>'))
urls.append(page('/kontakt/','Kontakt | Intelligenz Welt','Kontakt zu Intelligenz Welt.','<article class="art"><h1>Kontakt</h1><p>E-Mail: <a href="mailto:philipp.l.paulik@gmail.com">philipp.l.paulik@gmail.com</a></p></article>'))
imp=open('src/impressum.html.txt').read()
page('/impressum/','Impressum | Intelligenz Welt','Impressum','''<article class="art"><h1>Impressum</h1><h2>Angaben gemäß § 5 DDG</h2><p>Philipp Paulik<br>Mozartstraße 1<br>53819 Neunkirchen-Seelscheid<br>Nordrhein-Westfalen</p><h2>Kontakt</h2><p>E-Mail: philipp.l.paulik@gmail.com</p><h2>Verantwortlich für den Inhalt nach § 18 Abs. 2 MStV</h2><p>Philipp Paulik, Anschrift wie oben</p><h2>Haftung für Inhalte</h2><p>Als Diensteanbieter sind wir für eigene Inhalte auf diesen Seiten nach den allgemeinen Gesetzen verantwortlich. Wir sind jedoch nicht verpflichtet, übermittelte oder gespeicherte fremde Informationen zu überwachen. Bei Bekanntwerden von Rechtsverletzungen entfernen wir entsprechende Inhalte umgehend.</p><h2>Haftung für Links</h2><p>Unser Angebot enthält Links zu externen Websites Dritter, auf deren Inhalte wir keinen Einfluss haben. Für diese fremden Inhalte übernehmen wir keine Gewähr. Verantwortlich ist stets der jeweilige Anbieter. Die automatisch aggregierten News-Links führen zu den Originalquellen.</p><h2>Urheberrecht</h2><p>Die von den Seitenbetreibern erstellten Inhalte unterliegen dem deutschen Urheberrecht. News-Überschriften und Kurzteaser stammen von den jeweils verlinkten Quellen.</p></article>''')
page('/datenschutz/','Datenschutz | Intelligenz Welt','Datenschutzerklärung','''<article class="art"><h1>Datenschutzerklärung</h1><h2>Verantwortlicher</h2><p>Philipp Paulik, Mozartstraße 1, 53819 Neunkirchen-Seelscheid, philipp.l.paulik@gmail.com</p><h2>Hosting</h2><p>Diese Website wird als statische Seite über GitHub Pages (GitHub Inc., USA) ausgeliefert. Beim Aufruf verarbeitet der Hosting-Anbieter technisch notwendig Ihre IP-Adresse und Zugriffsdaten (Server-Logfiles). Rechtsgrundlage ist Art. 6 Abs. 1 lit. f DSGVO (stabiler, sicherer Betrieb).</p><h2>Keine Cookies, kein Tracking</h2><p>Wir setzen keine Cookies und keine Analyse- oder Werbe-Tools ein. Schriftarten werden vom System geladen, es werden keine externen Ressourcen eingebunden.</p><h2>Externe Links</h2><p>Beim Klick auf Links zu Drittseiten gelten deren Datenschutzbestimmungen.</p><h2>Ihre Rechte</h2><p>Sie haben das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung, Datenübertragbarkeit und Widerspruch sowie auf Beschwerde bei einer Datenschutz-Aufsichtsbehörde. Kontakt: philipp.l.paulik@gmail.com</p></article>''')
urls+= [BASE+'/impressum/',BASE+'/datenschutz/']
from iw_rss_embed import add_docs, write_widgets
urls.append(add_docs(page, OUT, BASE))
from iw_local_fit import emit as emit_local_fit
urls.append(emit_local_fit(page, OUT, BASE))
_b=os.path.join('..','content','branding','favicon.svg')
if os.path.isfile(_b): shutil.copy(_b,OUT+'/favicon.svg')
open(OUT+'/robots.txt','w').write('User-agent: *\nAllow: /\nDisallow: /guides/files/\nSitemap: %s/sitemap.xml\nSitemap: %s/news-sitemap.xml\n'%(BASE,BASE))
open(OUT+'/CNAME','w').write('intelligenz-welt.de\n')
open(OUT+'/.nojekyll','w').write('')
open(OUT+'/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>%s</loc></url>'%u for u in urls)+'</urlset>')
# news sitemap: only own articles within 2 days (none) -> empty valid
open(OUT+'/news-sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:news="http://www.google.com/schemas/sitemap-news/0.9"></urlset>')
rss=''.join('<item><title>%s</title><link>%s</link><guid>%s</guid><description>%s</description><pubDate>%s</pubDate><source url="%s">%s</source></item>'%(esc(i['title']),esc(i['url']),esc(i['url']),esc(i['sum']),email.utils.format_datetime(datetime.datetime.fromtimestamp(i['ts']).astimezone()),esc(i['url']),esc(i['src'])) for i in ai[:60] if i['ts'])
open(OUT+'/feed.xml','w').write('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>Intelligenz Welt</title><link>%s</link><description>KI- und LLM-News</description><language>de</language>%s</channel></rss>'%(BASE,rss))
json.dump(ai[:300],open(OUT+'/news.json','w'),ensure_ascii=False)
# Stable, noindex source-info pages, deliberately not appended to urls/sitemaps/RSS.
write_css(OUT)
page('/news/quellenarchiv/','Gesicherte KI-Meldungen | Intelligenz Welt','Dauerhaft gespeicherte Quelleninfos aus erlaubten RSS-Feeds.',licensed_archive_body(licensed,'Intelligenz Welt'),act='/news/')
licensed_noindex(OUT+'/news/quellenarchiv/index.html')
_p=__import__('pathlib').Path(OUT+'/news/index.html')
_p.write_text(_p.read_text().replace('<h1>KI-News</h1>','<h1>KI-News</h1><p><a href="/news/quellenarchiv/">Alle gesicherten heise-Quelleninfos →</a></p>',1))
for item in licensed:
    path=licensed_path(item)
    page(path,item['title']+' | Quelleninfo | Intelligenz Welt','Externe KI-Meldung mit RSS-Anrisstext und Original-Link.',licensed_body(item,'Intelligenz Welt','/news/quellenarchiv/'),act='/news/')
    licensed_noindex(OUT+path+'index.html')
# Stable, noindex draft preview (digital guides, nothing purchasable) - not in sitemap/RSS.
_g=os.path.join('src','guides.html')
if os.path.isfile(_g):
    os.makedirs(OUT+'/guides',exist_ok=True)
    shutil.copy(_g,OUT+'/guides/index.html')
    _gf=os.path.join('src','guides','files')
    if os.path.isdir(_gf):
        os.makedirs(OUT+'/guides/files',exist_ok=True)
        for _n in os.listdir(_gf):
            if _n.endswith(('.pdf','.txt','.jpg','.jpeg','.png','.webp')): shutil.copy(os.path.join(_gf,_n),OUT+'/guides/files/'+_n)
print('IW pages',len(urls))
# editorial articles (content/articles/*.json): rendered by tools/articles.py, see docs/EDITORIAL.md
import subprocess,sys
subprocess.check_call([sys.executable,'../tools/articles.py',OUT])
from iw_platform_directory import emit as build_directory
build_directory(page, OUT, BASE)
from iw_tools_hub import emit as build_tools_hub
build_tools_hub(page, OUT, BASE)
from iw_workbooks import emit as build_workbooks
build_workbooks(page, OUT)

# Partner API v1 (static JSON under /api/v1/ + /api/ docs; frozen format).
subprocess.check_call([sys.executable,'../tools/api.py',OUT])
from iw_search_focus import add as add_search_focus
add_search_focus(OUT, ai, NOW, src_mark)
from iw_platform import build_platform
build_platform(page, OUT, BASE)
# Anthropic-Schwerpunkt (/anthropic/): Hub, IPO, Modelle, FAQ (tools/iw_anthropic.py).
from iw_anthropic import build as build_anthropic_pages
build_anthropic_pages(page, OUT, BASE)
# KI-Glossar (/glossar/): Begriffsseiten mit Kurzantwort, FAQ-Schema und Quellen (tools/iw_glossar.py).
from iw_glossar import emit as emit_glossar
emit_glossar(page, OUT, BASE)
# Intelligenz Technik (/technik/ + /presse/): ComputerWissen-Sparte (tools/iw_technik.py).
from iw_technik import emit as emit_technik
emit_technik(page, OUT, BASE)
# Intelligenz Tools (/tools/): KI-Tool-Sparte (tools/iw_tools.py), nach dem Portrait-Hub.
from iw_tools import emit as emit_tools
emit_tools(page, OUT, BASE)
# Intelligenz Lernen und Intelligenz Business (tools/iw_silo.py).
from iw_silo import LERNEN, BUSINESS, emit as emit_silo
emit_silo(LERNEN, page, OUT, BASE)
emit_silo(BUSINESS, page, OUT, BASE)
# Schwerpunkt ChatGPT fuer Unternehmen: /chatgpt-business/ + /chatgpt-unternehmensprofil/ (tools/iw_chatgpt_business.py).
from iw_chatgpt_business import emit as emit_chatgpt_business
emit_chatgpt_business(page, OUT, BASE)
# Unternehmens-Bereiche (/openai/, /google/, /mistral/, /deepseek/, /spacexsi/, /microsoft/, /meta/, /alibaba/).
# Hub, Modelluebersicht, Unternehmens-/Finanzseite und FAQ je Anbieter (tools/iw_company_areas.py).
from iw_company_areas import build as build_company_areas
build_company_areas(page, OUT, BASE)
# Search index: last step of the build, so it also indexes pages created by the passes above.

# Curated versioned portraits, after editorial pages and the local search index.
subprocess.check_call([sys.executable,'../tools/portraits.py','iw',OUT])
from iw_reach import backlinks as add_pillar_backlinks
add_pillar_backlinks(OUT)

# English pilot (/en/): handpicked portraits, subdirectory + hreflang.
subprocess.check_call([sys.executable,'../tools/en_pilot.py',OUT])

# Reciprocal hreflang between the German and English hubs (idempotent post-pass).
subprocess.check_call([sys.executable,'../tools/iw_hreflang.py',OUT])

# Weitere Sprachausgaben (/es/, /nl/): Seiten, eigene Sitemaps und Feeds, hreflang-Gruppen.
subprocess.check_call([sys.executable,'../tools/iw_i18n.py',OUT])

# Author page (Philipp Paulik): built here so the route check sees it, idempotent.
subprocess.check_call([sys.executable,'../authorpage/authorpage.py','iw',OUT,'--assets','../authorpage/assets'])

# Final isolated pass: advertising, consent and activation gates (no third-party code by default).
subprocess.check_call([sys.executable,'../tools/monetization.py',OUT])

# Footer redesign: brand block + link columns (after monetization, which injects the consent button).
subprocess.check_call([sys.executable,'../tools/footer.py',OUT])

# Exit hint: free Tagesausgabe dialog on every page except /berichte/ (idempotent post-pass).
subprocess.check_call([sys.executable,'../tools/exit_intent.py',OUT])

# Removed Analysen area: GitHub Pages has no server redirects or 410, so each old URL is a small
# meta-refresh stub (canonical + noindex) pointing at the article overview. Not in sitemap/search/nav.
for _p in ['/analysen/']+['/artikel/%s/'%x for x in ('kimi-k25-agentic-swarm-revolution','seedance-2-ki-video-revolution','openclaw-chaos-sicherheit-ki','claude-4-6-opus-analyse')]:
    os.makedirs(OUT+_p,exist_ok=True)
    open(OUT+_p+'index.html','w',encoding='utf-8').write('<!doctype html><html lang="de"><head><meta charset="utf-8"><title>Seite verschoben | Intelligenz Welt</title><meta name="robots" content="noindex,follow"><link rel="canonical" href="%s/artikel/"><meta http-equiv="refresh" content="0; url=/artikel/"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body><p>Diese Seite gibt es nicht mehr. Weiter zu den <a href="/artikel/">Artikeln</a>.</p></body></html>'%BASE)

# Expanded About page (replaces the short /ueber-uns/ body); keep after monetization so the final shell is reused.
subprocess.check_call([sys.executable,'../tools/about.py',OUT])

subprocess.check_call([sys.executable,'../tools/share_iconify.py',OUT])

# Static in-article daily-report CTA, after all article renderers and consent passes.
subprocess.check_call([sys.executable,'../tools/report_breaker.py',OUT])

# KI-Pulse ticker under the header (build-time data, local icons, no runtime requests).
subprocess.check_call([sys.executable,'../tools/ticker.py',OUT])

# Lead-Wall-Seiten (Tagesausgabe DOI -> PDF-Gate): Anmelden/Bestaetigt/Abmelden + assets/leadwall.js
from leadwall import build_leadwall
build_leadwall(page, OUT, BASE)

# Shared Portraits disclosure, after all public header variants have been emitted.
from iw_portrait_nav import apply as apply_portrait_nav
apply_portrait_nav(OUT)
from iw_nav import apply as apply_iw_nav
apply_iw_nav(OUT)


# Homepage media references. Own-brand signs only; external references are linked text.
from pathlib import Path
_media = Path('../content/media-trust')
_media_home = Path(OUT) / 'index.html'
_media_html = _media_home.read_text(encoding='utf-8')
_media_marker = '<div id="iwd-media-slot"></div>'
if _media_html.count(_media_marker) != 1:
    raise RuntimeError('IW homepage media references anchor missing')
_media_html = _media_html.replace(_media_marker, (_media / 'home.html').read_text(encoding='utf-8'), 1)
_media_html = _media_html.replace('</head>', '<link rel="stylesheet" href="/assets/media-trust/rail.css?v=3"></head>', 1)
_media_home.write_text(_media_html, encoding='utf-8')
shutil.copytree(_media, Path(OUT) / 'assets/media-trust', dirs_exist_ok=True, ignore=shutil.ignore_patterns('*.html'))

# Empty ad slots + first-party loader (m.* Werbung). Invisible without an active campaign. Keep last.
subprocess.check_call([sys.executable,'../tools/ads_slots.py',OUT])

# Editorial redesign sheet (structure from the KI-Fachblatt system, IW type unchanged).
# Last stylesheet in the head on purpose.
subprocess.check_call([sys.executable,'../tools/iw_redesign.py',OUT])

# Widgets are script-free and excluded from the site's consent and advertising passes.
write_widgets(OUT, BASE)

from iw_workbooks import protect_confirmation
protect_confirmation(OUT)

# AEO-Nachruestung: Antwortbloecke, FAQ-Schema, Brotkrume, Querverweise (tools/iw_aeo.py).
# Laeuft vor dem Suchindex, damit die neuen Abschnitte mitindexiert werden.
subprocess.check_call([sys.executable,'../tools/iw_aeo.py',OUT])

subprocess.check_call([sys.executable,'../tools/search.py',OUT])
