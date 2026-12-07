"""Static current-reading carousel for the empty IW search state."""
import datetime
import hashlib
import html
import re
from itertools import zip_longest
from pathlib import Path
from urllib.parse import urlsplit

from articles import load

CSS = """
.iw-focus{margin:28px 0 42px;--shown:1;--gap:12px}
.iw-focus[hidden],.iw-focus-controls[hidden]{display:none}
.iw-focus-head{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:12px}
.iw-focus-head h2{font-size:clamp(20px,3vw,27px);letter-spacing:-.025em;line-height:1.15;margin:0}
.iw-focus-controls{display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.iw-focus-controls button{display:inline-flex;align-items:center;justify-content:center;min-height:44px;min-width:44px;padding:4px 10px;border:1px solid var(--line);border-radius:8px;font:inherit;font-size:13px;font-weight:650;background:var(--bg);color:var(--fg);cursor:pointer}
.iw-focus-controls button:hover{border-color:var(--ac);color:var(--ac)}
.iw-focus-controls button:focus-visible,.iw-focus-card:focus-visible,.iw-focus-track:focus-visible{outline:2px solid var(--ac);outline-offset:2px}
.iw-focus-track{display:grid;grid-auto-flow:column;grid-auto-columns:calc((100% - (var(--shown) - 1) * var(--gap)) / var(--shown));gap:var(--gap);overflow-x:auto;overscroll-behavior-inline:contain;scroll-snap-type:x mandatory;list-style:none;padding:4px 0 10px;margin:0}
.iw-focus-track>li{min-width:0;scroll-snap-align:start}
.iw-focus-card{display:flex;flex-direction:column;min-width:0;height:100%;padding:14px;border:1px solid var(--line);border-radius:13px;background:var(--soft);color:var(--fg);overflow-wrap:anywhere}
.iw-focus-card:hover{border-color:var(--ac);color:var(--fg)}.iw-focus-card:hover strong{color:var(--ac)}
.iw-focus-title{display:flex;gap:8px;align-items:flex-start;font-size:15px;line-height:1.3}
.iw-focus-title .si,.iw-focus-title img,.iw-focus-dot{width:20px;height:20px;display:inline-flex;align-items:center;justify-content:center;flex:none;object-fit:contain}
.iw-focus-dot{border-radius:5px;background:var(--bg);color:var(--mut);font-size:9px;font-weight:750}
.iw-focus-sub,.iw-focus-excerpt{margin:8px 0 0;color:var(--mut);font-size:13px;line-height:1.38;display:-webkit-box;-webkit-box-orient:vertical;overflow:hidden}
.iw-focus-sub{-webkit-line-clamp:2;color:var(--fg)}.iw-focus-excerpt{-webkit-line-clamp:3}
.iw-focus-domain{margin-top:auto;padding-top:12px;color:var(--mut);font-size:12px}
@media(min-width:800px){.iw-focus{--shown:3;--gap:14px}}
@media(min-width:1050px){.iw-focus{--shown:4}}
@media(min-width:1280px){.iw-focus{--shown:5}}
"""
JS = r"""(() => {
  const box=document.querySelector('.iw-focus'), input=document.getElementById('sq');
  if(!box||!input)return;
  const track=box.querySelector('.iw-focus-track'), controls=box.querySelector('.iw-focus-controls');
  const toggle=box.querySelector('[data-focus-toggle]');
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  let paused=reduced.matches;
  controls.hidden=false;
  function paint() {
    toggle.textContent=paused?'Rotation starten':'Rotation pausieren';
    toggle.setAttribute('aria-pressed',String(paused));
  }
  function showWhenEmpty() { box.hidden=Boolean(input.value.trim()); }
  function move(direction,animate=true) {
    if(box.hidden)return;
    const items=[...track.children];
    if(items.length<2)return;
    const max=Math.max(0,track.scrollWidth-track.clientWidth);
    const step=items[1].offsetLeft-items[0].offsetLeft;
    if(max<2||step<1)return;
    const x=track.scrollLeft;
    const next=direction>0?(x>max-3?0:Math.min(max,x+step)):(x<3?max:Math.max(0,x-step));
    track.scrollTo({left:next,behavior:animate&&!reduced.matches?'smooth':'instant'});
  }
  function pause() {paused=true;paint();}
  toggle.addEventListener('click',()=>{paused=!paused;paint();});
  box.querySelector('[data-focus-prev]').addEventListener('click',()=>move(-1));
  box.querySelector('[data-focus-next]').addEventListener('click',()=>move(1));
  track.addEventListener('pointerdown',e=>{if(e.pointerType==='touch'||e.pointerType==='pen')pause();},{passive:true});
  track.addEventListener('keydown',e=>{
    if(e.target===track&&(e.key==='ArrowLeft'||e.key==='ArrowRight')){
      e.preventDefault();move(e.key==='ArrowRight'?1:-1);
    }
  });
  input.addEventListener('input',showWhenEmpty);
  input.closest('form')?.addEventListener('submit',showWhenEmpty);
  window.addEventListener('pageshow',showWhenEmpty);
  reduced.addEventListener?.('change',()=>{if(reduced.matches)pause();});
  let visible=true;
  if('IntersectionObserver' in window)new IntersectionObserver(items=>{
    visible=items.some(item=>item.isIntersecting);
  },{threshold:0.1}).observe(box);
  window.setInterval(()=>{
    if(!paused&&visible&&!document.hidden&&!box.hidden&&!box.matches(':hover')&&!box.contains(document.activeElement))move(1);
  },7000);
  paint(); showWhenEmpty();
})();"""


def esc(x):
    return html.escape(str(x),quote=True)


def plain(s, n=240):
    t=re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', html.unescape(str(s or '')))).strip()
    if len(t)>n:
        return t[:n].rsplit(' ',1)[0]+' …'
    return t


def pick(ai, now, src_mark):
    own=[]
    for a in load(now,set()):
        if a.get('sponsored') or a['section']=='ueberblick':
            continue
        if not (now-datetime.timedelta(days=14) <= a['_pub'] <= now):
            continue
        sub=plain(a.get('dek'),140)
        excerpt=next((plain(block['x'],250) for block in a['body'] if block.get('t')=='p' and block.get('x')), '')
        own.append((a['_pub'], {
            'url':'/artikel/'+a['slug']+'/',
            'title':plain(a['title'],155), 'subtitle':sub, 'excerpt':excerpt,
            'domain':'intelligenz-welt.de', 'external':False,
            'mark':'<img width="20" height="20" src="/assets/branding/favicon-48.png" alt="" decoding="async">'}))
    internal=[x for _,x in sorted(own,key=lambda row:row[0],reverse=True)[:5]]
    external=[]
    seen=set()
    counts={}
    for a in ai:
        url=str(a.get('url') or '').strip()
        try:
            u=urlsplit(url)
        except ValueError:
            continue
        title=plain(a.get('title'),155)
        domain=(u.hostname or '').removeprefix('www.')
        canonical=u._replace(fragment='',query='').geturl()
        if u.scheme!='https' or u.username or u.password or not domain or not title or canonical in seen or counts.get(domain,0)>=2:
            continue
        if domain=='intelligenz-welt.de' or a.get('sponsored'):
            continue
        source=str(a.get('src') or '').strip()
        mark=src_mark(source) if source else '<span class="iw-focus-dot" aria-hidden="true">↗</span>'
        external.append({'url':url,'title':title,'subtitle':plain(a.get('subtitle'),140),
                         'excerpt':plain(a.get('sum'),210),'domain':domain,'external':True,'mark':mark})
        counts[domain]=counts.get(domain,0)+1
        seen.add(canonical)
        if len(external)==5:break
    return [card for pair in zip_longest(internal,external) for card in pair if card]


def card(row):
    subtitle=f'<span class="iw-focus-sub">{esc(row["subtitle"])}</span>' if row['subtitle'] else ''
    excerpt=f'<span class="iw-focus-excerpt">{esc(row["excerpt"])}</span>' if row['excerpt'] else ''
    attrs=' target="_blank" rel="noopener noreferrer"' if row['external'] else ''
    return (f'<li><a class="iw-focus-card" href="{esc(row["url"])}"{attrs}>'
            f'<span class="iw-focus-title">{row["mark"]}<strong>{esc(row["title"])}</strong></span>'
            +subtitle+excerpt+f'<span class="iw-focus-domain">{esc(row["domain"])}</span></a></li>')


def add(out, ai, now, src_mark):
    rows=pick(ai,now,src_mark)
    if not rows:return
    out=Path(out)
    assets=out/'assets'
    assets.mkdir(exist_ok=True)
    names=[]
    for suffix,data in [('css',CSS),('js',JS)]:
        filename='search-focus-'+hashlib.sha256(data.encode()).hexdigest()[:12]+'.'+suffix
        (assets/filename).write_text(data,encoding='utf-8')
        names.append(filename)
    cards=''.join(map(card,rows))
    section=('<section class="iw-focus" aria-labelledby="iw-focus-title">'
             '<div class="iw-focus-head"><h2 id="iw-focus-title">Aktuell im Fokus</h2>'
             '<div class="iw-focus-controls" hidden><button type="button" data-focus-prev aria-label="Vorherige Meldung">←</button>'
             '<button type="button" data-focus-next aria-label="Nächste Meldung">→</button>'
             '<button type="button" data-focus-toggle aria-pressed="false">Rotation pausieren</button></div></div>'
             '<ul class="iw-focus-track" tabindex="0" aria-label="Aktuelle Artikel und Meldungen">'+cards+'</ul></section>')
    f=out/'suche/index.html'
    content=f.read_text(encoding='utf-8')
    marker='<p id="sstatus"'
    if content.count(marker)!=1: raise ValueError('Search results insertion marker missing')
    content=content.replace(marker,section+marker,1)
    content=content.replace('</head>',f'<link rel="stylesheet" href="/assets/{names[0]}"></head>',1)
    content=content.replace('</body>',f'<script src="/assets/{names[1]}" defer></script></body>',1)
    f.write_text(content,encoding='utf-8')
