"""Private, offline-capable publisher: JSON snapshot → reproducible magazine PDF.
Does not mail, publish, overwrite archives or alter an existing report."""
from pathlib import Path
from datetime import datetime
import argparse,html,json,re,subprocess,tempfile,shutil,hashlib,os
from urllib.parse import urlsplit
ROOT=Path(__file__).parent
ACCENT='#1d6bc0'
U='https://intelligenz-welt.de'
TITLES={'daily':'Tagesausgabe','weekly':'Wochenausgabe','radar':'Modell-Radar','news':'KI-News'}
e=lambda v:html.escape(str(v or ''),quote=True)
def href(x):
 try:
  p=urlsplit(str(x));return e(x) if p.scheme=='https' and p.netloc and not p.username and not p.password else ''
 except ValueError:return ''
def clean(v,n=230):
 s=' '.join(str(v or '').split())
 return e((s[:max(1,n-1)].rsplit(' ',1)[0]+'…') if len(s)>n and ' ' in s[:n] else s[:n])
def dt(x):
 if not x:return ''
 try:return datetime.fromisoformat(x.replace('Z','+00:00')).strftime('%d.%m.%Y')
 except ValueError:return clean(x,24)
def version(data,kind):
 val=data.get('issue_id','')
 if isinstance(val,str) and re.fullmatch(r'[A-Za-z0-9-]{4,40}',val):return val
 return ('IW-'+kind+'-'+datetime.fromisoformat(data['generated_at']).date().strftime('%Y%m%d'))
def entries(it):
 if not it:return []
 return [x for x in it if isinstance(x,dict) and x.get('title') and href(x.get('url'))]
def summary(x,n):
 return clean(x.get('summary') or x.get('description'),n)
def render(d):
 kind=d.get('kind')
 if kind not in TITLES:raise ValueError('unsupported edition')
 title=TITLES[kind]; issue=version(d,kind)
 all_entries=entries(d.get('articles') or d.get('items') or d.get('entries'))
 spotlight=entries([d.get('lead')]);lead=spotlight[0] if spotlight else None
 cap=19 if kind in ('weekly','radar') else 13
 all_entries=all_entries[:cap]
 if not lead and all_entries and kind not in ('radar','news'):lead=all_entries.pop(0)
 period=d.get('period') or {}
 label=clean(period.get('label') or d.get('date_iso') or dt(d.get('generated_at')),82)
 label=label or clean(d.get('cutoff'),60)
 sid=e(issue)
 dated=e(dt(d.get('cutoff') or d.get('generated_at')))
 deck={
 'daily':'Die wichtigsten KI-Meldungen des Berliner Tages',
 'weekly':'Eine Woche KI-Nachrichten, in Ruhe nachlesen',
 'radar':'Modelle und dokumentierte Eigenschaften aus dem IW-Radar',
 'news':'Schlagzeilen mit Originalquellen, kompakt zum Nachlesen'}[kind]
 if d.get('fallback') or not (lead or all_entries):deck='Archiv- oder Verfügbarkeitshinweise'
 chunks=[all_entries[x:x+5] for x in range(0,len(all_entries),5)]
 head='''<!doctype html><html lang="de"><head><meta charset="utf-8"><title>{title} · {issue}</title><link rel="stylesheet" href="edition.css"><style>@page{{@top-right{{content:"{issue} / {dated}"}}}}</style></head><body><main>'''.format(title=e(title),issue=sid,dated=dated)
 css_photo={'daily':0,'weekly':1,'radar':3,'news':2}[kind]
 qx=-(css_photo%2)*627;qy=-(css_photo//2)*627
 visual=f'<svg xmlns="http://www.w3.org/2000/svg" aria-hidden="true" viewBox="0 0 627 627" preserveAspectRatio="xMidYMid slice"><image href="iw-concepts.jpg" x="{qx}" y="{qy}" width="1254" height="1254"/></svg>'
 cover=f'''<section class="cover {'paper' if kind in ('weekly','radar') else ''}"><div class="visual">{visual}</div><div class="front"><div class="mast"><a href="{U}/" class="brand"><img src="iw-logo.svg" alt=""> Intelligenz Welt</a><span>{sid} · {label}</span></div><header><h1>{e(title)}</h1><p class="deck">{e(deck)}</p></header></div><div class="cover-foot"><span>© Intelligenz Welt</span><span>01</span></div></section>'''
 notice=''.join(f'<p>{clean(x,240)}</p>' for x in (d.get('notices') or ([d['description']] if d.get('description') else []))[:3])
 notice=f'<aside class="notice">{notice}</aside>' if notice else ''
 heading='Modellkarten' if kind=='radar' else 'Meldungen'
 toc=['<section class="sheet" id="inhalt"><h2>Inhalt</h2><p class="lead">'+label+'</p>']
 toc += ['<div class="stats"><div><b>'+str(len(all_entries)+bool(lead))+'</b>Beiträge in dieser Ausgabe</div><div><b>'+str(len(chunks)+bool(lead))+'</b>Redaktionelle Seiten</div><div><b>01</b>Quellen- und Impressumsseite</div></div><nav class="toc" aria-label="Inhaltsverzeichnis">']
 if lead:toc+=['<a href="#fokus"><strong>Im Fokus</strong></a>']
 toc += [f'<a href="#seite-{i}"><strong>{heading} {i:02d}</strong></a>' for i in range(1,len(chunks)+1)]
 toc+=['<a href="#impressum"><strong>Impressum und Datenstand</strong></a></nav>'+notice+'</section>']
 if not lead and not all_entries:
  toc += ['<section class="sheet"><h2>Keine Beiträge im ausgewählten Zeitraum</h2><p class="lead">Für diese Ausgabe liegen keine passenden Einträge vor. Es wurden keine Artikel aus einem anderen Zeitraum ersetzt oder ergänzt.</p></section>']
 if lead:
  toc += [f'<section class="sheet" id="fokus"><h2>Im Fokus</h2><div class="hero-panel"><p>{e(dt(lead.get("published_at")))}</p><h3>{clean(lead["title"],180)}</h3><p>{summary(lead,520)}</p><a href="{href(lead["url"])}">Originalartikel bei Intelligenz Welt</a></div><p class="credits">Redaktionelle Beschreibung aus dem Originalbeitrag. Falls keine Beschreibung vorliegt, wird kein Teaser ergänzt.</p></section>']
 for i,chunk in enumerate(chunks,1):
  toc += [f'<section class="sheet" id="seite-{i}"><h2>{heading} {i:02d}</h2><p class="lead">{label}</p><div class="{"article-grid" if kind=="radar" or i%2==0 else "rows"}">']
  for x in chunk:
   stamp=dt(x.get('published_at') or x.get('date'))
   src=clean(x.get('source') or x.get('category'),50)
   link=href(x['url'])
   lines=summary(x,230)
   if kind=='radar':
    details=[clean(x.get('pipeline_tag'),40)]
    for key,label_de in [('downloads','Downloads'),('likes','Likes')]:
     if isinstance(x.get(key),int):details.append(f'{x[key]:,}'.replace(',','.')+' '+label_de)
    lines=' · '.join(v for v in details if v)
    if x.get('rank') is not None:src=f'Trendplatz {int(x["rank"])} · '+src
   toc += [f'<article><time>{e(stamp)}</time><small> {src}</small><h3><a href="{link}">{clean(x["title"],142)}</a></h3>'+ (f'<p>{lines}</p>' if lines else '')+'</article>']

  toc+=['</div></section>']
 src=href(d.get('feed_url') or d.get('source_url'))
 cutoff=clean(d.get('cutoff') or d.get('source_timestamp') or d.get('generated_at'),70)
 generated=clean(d.get('generated_at'),70)
 source_note=f'<a href="{src}">Datenquelle öffnen</a>' if src else ''
 legal=f'''<section class="sheet" id="impressum"><h2>Impressum und Datenstand</h2><p class="lead">{e(title)} von Intelligenz Welt · {sid}</p><div class="meta-grid"><div><h3>Herausgeber und Kontakt</h3><address>Philipp Paulik<br>Mozartstraße 1<br>53819 Neunkirchen-Seelscheid<br>Deutschland</address><p><a href="mailto:philipp.l.paulik@gmail.com">philipp.l.paulik@gmail.com</a><br><a href="{U}/impressum/">Online-Impressum</a> · <a href="{U}/datenschutz/">Datenschutz</a></p></div><div><h3>Redaktion</h3><p>Inhaltlich verantwortlich: Philipp Paulik, Anschrift wie links.</p><p>Redaktionsschluss: {cutoff}<br>PDF erstellt: {generated}</p></div></div>
<aside class="notice"><b>Quellen und Einordnung</b><p>Artikel und Modellkarten sind verlinkt. Fremde Meldungen werden als verlinkte Schlagzeilen mit Originalquelle wiedergegeben. Der Stand kann sich ändern. Titelmotiv: KI-Illustration, Layout und Logo: Intelligenz Welt.</p><p>{source_note}</p></aside>{notice}</section>'''
 return head+cover+''.join(toc)+legal+'</main></body></html>'
def generate(source,dest,cli,browser,assets=None):
 raw=source.read_bytes()
 if len(raw)>1_500_000:raise ValueError('snapshot too large')
 d=json.loads(raw)
 html=render(d)
 dest.parent.mkdir(parents=True,exist_ok=True)
 assets=Path(assets) if assets else ROOT/'assets'
 with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
  stage=Path(tmp)
  for f in ('edition.css','iw-logo-margin.svg','iw-logo.svg','iw-concepts.jpg'):shutil.copyfile(assets/f,stage/f)
  (stage/'index.html').write_text(html,encoding='utf-8')
  path=stage/'final.pdf'
  proc=subprocess.run([cli,'build','index.html','--executable-browser',browser,'--timeout','45','-o',str(path)],cwd=stage,capture_output=True,text=True,timeout=100)
  if proc.returncode or not path.is_file() or path.stat().st_size>4_000_000:raise RuntimeError('PDF build failed or exceeded size: '+proc.stderr[-1800:])
  os.replace(path,dest)
  return dest
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('snapshot',type=Path);p.add_argument('pdf',type=Path)
 p.add_argument('--cli',default='vivliostyle');p.add_argument('--browser',default='chromium')
 a=p.parse_args()
 print(generate(a.snapshot,a.pdf,a.cli,a.browser))
