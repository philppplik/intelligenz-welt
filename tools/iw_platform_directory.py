"""Reviewed AI tool and evaluation profiles; fully static and crawlable."""
import hashlib
import html
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

from benchmark_method import CSS as METHOD_CSS, method, example
from iw_portrait_heading import CSS as HEADING_CSS, render as portrait_heading

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'content/iw-directories'
DATE = '2026-12-07'
GROUPS = {
 'ki-plattformen': {
   'name':'KI-Plattformen',
   'description':'KI-Dienste im Porträt: was sie für Bilder, Videos, Recherche, Workflows und App-Entwicklung tatsächlich leisten und wo ihre Grenzen liegen.',
   'sections':{'creative':'Bild, Video und Audio','builders':'Apps, Design und Automatisierung','assistants':'Recherche, Assistenz und Agenten'},
 },
 'ki-benchmarks': {
   'name':'KI-Analysen & Benchmarks',
   'description':'Arena, Artificial Analysis, Epoch AI und weitere KI-Analysen im Porträt: Was die Tests messen, wie sich Ranglisten lesen lassen und wo Vergleiche scheitern.',
   'sections':{'evaluation':'Analysen, Präferenztests und Benchmarks'},
 },
}
CSS = """
.iwd{padding-bottom:44px}
.iwd-index h2{scroll-margin-top:85px}.iwd-shortcuts{display:flex;flex-wrap:wrap;gap:8px;margin:17px 0}.iwd-shortcuts a{padding:7px 12px;background:var(--soft);border-radius:8px}.iwd-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}.iwd-card{min-width:0;background:var(--soft);padding:16px;border-radius:12px}.iwd-card h3{line-height:1.16;font-size:19px;margin:8px 0}.iwd-card p{color:var(--mut);font-size:14px;margin:0}
.iwd-symbol,.iwd-mark{width:128px;height:53px;display:inline-flex;align-items:center;justify-content:center;vertical-align:middle;border-radius:8px;overflow:hidden}.iwd-mark{width:160px;height:64px;background:#fff;padding:9px;max-width:100%}.iwd-mark-dark{background:#122540}.iwd-mark img{width:100%;height:100%;object-fit:contain}.iwd-symbol svg{display:block;width:100%;height:100%}
.iwd-article{max-width:840px;padding-inline:0}.iwd-article h1{margin:.5em 0;letter-spacing:-.034em;overflow-wrap:anywhere}.iwd-article .iwd-intro{font-size:20px;line-height:1.5}.iwd-article .iwd-meta{color:var(--mut);font-size:13px;margin:3px 0 10px}.iwd-article a{text-decoration:underline;text-underline-offset:.18em}.iwd-article h2{margin-top:24px}.iwd-article nav{font-size:14px;color:var(--mut);margin-bottom:20px}.iwd-article .iwd-panel{background:var(--soft);border-radius:12px;padding:4px 16px 10px;margin:14px 0}.iwd-article .iwd-panel h2{margin-top:10px}
.iwd-figure{margin:28px 0}.iwd-figure img{display:block;width:100%;height:auto;border-radius:8px}.iwd-figure figcaption{font-size:13px;color:var(--mut);margin-top:8px}.iwd-meta a,.iwd-card a,.iwd-article li a{overflow-wrap:anywhere}.iwd-category{margin:36px 0}
.iwd-filter{margin-block:20px}.iwd-filter label{display:block;font-weight:650;margin-bottom:5px}.iwd-filter input{width:min(100%,460px);min-height:44px;background:var(--bg);color:var(--fg);border:1px solid var(--line);border-radius:8px;padding:8px 12px;font:inherit}.iwd-filter [role=status]{color:var(--mut);margin:7px 0;font-size:13px}.iwd-card[hidden],.iwd-category[hidden],.iwd-filter[hidden]{display:none}
@media(max-width:900px){.iwd-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:540px){.iwd-grid{grid-template-columns:1fr}.iwd-article h1{font-size:clamp(32px,8vw,40px)}}
""" + HEADING_CSS + METHOD_CSS

FILTER_JS = r'''(() => {
  const box = document.querySelector('.iwd-filter');
  if (!box) return;
  const input = box.querySelector('input');
  const status = box.querySelector('[role=status]');
  const cards = [...document.querySelectorAll('.iwd-card')];
  const sections = [...document.querySelectorAll('.iwd-category')];
  const norm = (text) => text.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  const catalog = cards.map(card => [card, norm(card.textContent)]);
  function apply() {
    const terms = norm(input.value).trim().split(/\s+/).filter(Boolean);
    let shown = 0;
    for (const [card, text] of catalog) {
      card.hidden = !terms.every(term => text.includes(term));
      if (!card.hidden) shown++;
    }
    for (const section of sections) section.hidden = !section.querySelector('.iwd-card:not([hidden])');
    status.textContent = shown ? shown + ' von ' + cards.length + ' Porträts' : 'Keine passenden Porträts';
  }
  input.addEventListener('input', apply);
  box.hidden = false;
  apply();
})();'''

def esc(s):
    return html.escape(str(s),quote=True)


def valid_url(value):
    p=urlsplit(value)
    return p.scheme=='https' and p.hostname and not p.username and not p.password


def checked_date(row):
    if 'checked' not in row:
        return DATE
    value = row['checked']
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        raise ValueError(f'Invalid checked date: {row["slug"]}')
    return date.fromisoformat(value).isoformat()


def format_date(value):
    d = date.fromisoformat(value)
    months = ('Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember')
    return f'{d.day}. {months[d.month-1]} {d.year}'


def load():
    groups={}
    for key,group in GROUPS.items():
        rows=[]
        seen=set()
        for cat in group['sections']:
            path=DATA/(cat+'.json')
            if not path.is_file():
                continue
            for row in json.loads(path.read_text(encoding='utf-8')):
                s=row['slug']
                if s in seen or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',s):
                    raise ValueError(f'Invalid directory slug: {key}/{s}')
                seen.add(s)
                for k in ('name','summary','detail','good_for','limits'):
                    if not isinstance(row[k],str) or not row[k].strip():
                        raise ValueError(f'Missing text in {s}:{k}')
                if not valid_url(row['official']) or len(row['sources'])<2 or any(not label or not valid_url(url) for label,url in row['sources']):
                    raise ValueError(f'Invalid sources: {s}')
                checked_date(row)
                row['category']=cat
                rows.append(row)
        groups[key]=rows
    return groups


def item_path(key,row):
    return '/'+key+'/'+row['slug']+'/'


def marker(row, logos):
    # The asset mapping is explicitly reviewed; unverified hints in data never create a logo.
    asset=logos.get(row['slug'])
    if asset:
        badge=' iwd-mark-dark' if asset.get('bg')=='dark' else ''
        return (f'<span class="iwd-mark{badge}"><img src="/assets/portrait-logos/{esc(asset["file"])}" '
                f'alt="{esc(asset["label"])}" width="128" height="53" loading="lazy" decoding="async"></span>')
    palettes=[('#e5efff','#1e519b'),('#e5f4ed','#17624e'),('#fbefdf','#844516'),('#f0eafa','#603a95')]
    a=int(hashlib.sha256(row['slug'].encode()).hexdigest()[:4],16)
    bg,fg=palettes[a%len(palettes)]
    shapes={
      'creative':'<circle cx="61" cy="27" r="13"/><path d="M75 16h21v21H75zM32 36l10-17 10 17z"/>',
      'builders':'<rect x="34" y="13" width="59" height="29" rx="6"/><path d="M45 23l-5 5 5 5m34-10 5 5-5 5m-14-14-6 17"/>',
      'assistants':'<path d="M41 13h45v25H66l-10 6v-6H41zM48 22h28m-28 7h20"/>',
      'evaluation':'<path d="M36 40h58M43 40V26h9v14m9 0V17h9v23m9 0V11h9v29"/><circle cx="92" cy="12" r="3"/>',
    }
    return (f'<span class="iwd-symbol" aria-hidden="true"><svg viewBox="0 0 128 53" xmlns="http://www.w3.org/2000/svg">'
            f'<rect width="128" height="53" rx="8" fill="{bg}"/><g stroke="{fg}" stroke-width="2.4" fill="none" stroke-linejoin="round">'
            +shapes[row['category']]+'</g></svg></span>')


def safe_graph(values):
    return {'@context':'https://schema.org','@graph':values}


def _logo_map():
    p=DATA/'logos.json'
    if not p.is_file():
        return {}
    map_=json.loads(p.read_text(encoding='utf-8'))
    manifest=json.loads((ROOT/'content/portrait-logos/manifest.json').read_text(encoding='utf-8'))
    return {slug: {**manifest[item['asset']],'label':item['label']} for slug,item in map_.items()}


def emit(page,out,base):
    out=Path(out)
    groups=load(); imgs=_logo_map()
    version=hashlib.sha256(CSS.encode()).hexdigest()[:12]
    css_name=f'directory-{version}.css'
    dir_=out/'assets'
    dir_.mkdir(exist_ok=True)
    (dir_/css_name).write_text(CSS,encoding='utf-8')
    js_name='directory-'+hashlib.sha256(FILTER_JS.encode()).hexdigest()[:12]+'.js'
    (dir_/js_name).write_text(FILTER_JS,encoding='utf-8')
    figures={}
    meta_path=DATA/'figures.json'
    if meta_path.is_file():
        figures=json.loads(meta_path.read_text(encoding='utf-8'))
        figure_dir=dir_/'iw-directory'
        figure_dir.mkdir(exist_ok=True)
        for slug,f in figures.items():
            filename=f['file']
            if not re.fullmatch(r'[a-z0-9-]+[.]png',filename) or not valid_url(f['source']) or not valid_url(f['license']):
                raise ValueError(f'Invalid directory figure: {slug}')
            blob=(DATA/'assets'/filename).read_bytes()
            if hashlib.sha256(blob).hexdigest()!=f['sha256']:
                raise ValueError(f'Directory figure checksum mismatch: {slug}')
            (figure_dir/filename).write_bytes(blob)
    pages=[]
    lastmod={}
    for key,rows in groups.items():
        if not rows: continue
        meta=GROUPS[key]; index='/'+key+'/'; name=meta['name']
        def write(p,title,description,body,ld):
            pages.append(page(p,title+' | Intelligenz Welt',description,body,ld))
            path=out/p.strip('/')/'index.html'
            path.write_text(path.read_text(encoding='utf-8').replace('</head>',f'<link rel="stylesheet" href="/assets/{css_name}"></head>',1),encoding='utf-8')
        sibling=next(k for k in GROUPS if k!=key)
        groups_html=[]; anchors=[]
        for cat, title in meta['sections'].items():
            subset=[r for r in rows if r['category']==cat]
            if not subset: continue
            anchors.append(f'<a href="#{cat}">{esc(title)} · {len(subset)}</a>')
            card_html=''.join(f'<article class="iwd-card">{marker(r,imgs)}<h3><a href="{item_path(key,r)}">{esc(r["name"])}</a></h3><p>{esc(r["summary"])}</p></article>' for r in subset)
            groups_html.append(f'<section class="iwd-category" id="{cat}"><h2>{esc(title)}</h2><div class="iwd-grid">{card_html}</div></section>')
        cross=f'<a href="/{sibling}/">{esc(GROUPS[sibling]["name"])}</a>' if groups[sibling] else ''
        items=[{'@type':'ListItem','position':i,'name':r['name'],'url':base+item_path(key,r)} for i,r in enumerate(rows,1)]
        subtitle = 'KI-Analysten & Benchmarks' if key == 'ki-benchmarks' else name
        lead=('<main class="w iwd iwd-index">'+portrait_heading(subtitle,meta['description'])+
              '<nav class="iwd-shortcuts" aria-label="Bereiche">'
              +''.join(anchors)+cross+'</nav>'
              '<div class="iwd-filter" hidden><label for="iw-directory-query">Porträts filtern</label>'
              '<input type="search" id="iw-directory-query" placeholder="Name oder Einsatzgebiet"><p role="status"></p></div>'
              +''.join(groups_html)+'</main>'+f'<script src="/assets/{js_name}" defer></script>')
        lastmod[base+index]=max(checked_date(r) for r in rows)
        write(index,name,meta['description'],lead,safe_graph([
              {'@type':'CollectionPage','@id':base+index+'#collection','name':name,'description':meta['description'],
               'url':base+index,'inLanguage':'de','mainEntity':{'@type':'ItemList','numberOfItems':len(items),'itemListElement':items}},
        ]))
        for row in rows:
            p=item_path(key,row); checked=checked_date(row); lastmod[base+p]=checked; title=row['name']; cat=row['category']; table=meta['sections'][cat]
            refs=''.join(f'<li><a href="{esc(url)}">{esc(label)}</a></li>' for label,url in row['sources'])
            siblings=[r for r in rows if r['category']==cat and r['slug']!=row['slug']]
            related=''.join(f'<li><a href="{item_path(key,r)}">{esc(r["name"])}</a></li>' for r in siblings[:4])
            note='IW-Symbolgrafik, kein offizielles Logo.'
            if row['slug'] in imgs:
                img=imgs[row['slug']]
                credit=f' · {esc(img["credit"])}' if img.get('license_url') else ''
                license_link=f' · <a href="{esc(img["license_url"])}">{esc(img.get("license_label","CC BY 4.0"))}</a>' if img.get('license_url') else ''
                note=esc(img['label'])+credit+license_link+f' · <a href="{esc(img["source"])}">Bildquelle und Rechtehinweis</a>'
                if img.get('trademark_notice'):
                    note+=' · '+esc(img['trademark_notice'])
            labels=('Wie funktioniert es?','Wofür ist es geeignet?','Wo liegen die Grenzen?') if key=='ki-plattformen' else ('Was wird untersucht?','Wie liest man die Ergebnisse?','Was sagen die Ergebnisse nicht?')
            figure=''
            f=figures.get(row['slug']) if key=='ki-benchmarks' else None
            if f:
                figure=(f'<figure class="iwd-figure"><img src="/assets/iw-directory/{esc(f["file"])}" alt="{esc(f["alt"])}"'
                        f' width="{int(f["width"])}" height="{int(f["height"])}" loading="lazy" decoding="async">'
                        f'<figcaption>{esc(f["caption"])} <a href="{esc(f["source"])}">{esc(f["credit"])}</a>'
                        f' · <a href="{esc(f["license"])}">CC BY 4.0</a> · Originalgrafik, unverändert</figcaption></figure>')
            details=''.join('<section'+(' class="iwd-panel"' if i==1 else '')+f'><h2>{q}</h2><p>{esc(row[k])}</p></section>' for i,(q,k) in enumerate(zip(labels,('detail','good_for','limits'))))
            from iw_workbooks import card as workbook_card
            workbook, workbook_sd=workbook_card(row['slug'],key)
            body=(f'<main class="w iwd"><article class="art iwd-article"><nav aria-label="Brotkrumen"><a href="/">Start</a> / <a href="{index}">{esc(name)}</a></nav>'
                  +marker(row,imgs)+f'<p class="iwd-meta">{note}</p><h1>{esc(title)}</h1><p class="iwd-intro">{esc(row["summary"])}</p>'
                  f'<p class="iwd-meta"><a href="{index}#{cat}">{esc(table)}</a> · Stand <time datetime="{checked}">{format_date(checked)}</time></p>'
                  +details+method(row, "iwd-panel")+example(row, "iwd-panel")+figure+workbook+f'<p><a href="{esc(row["official"])}">Offizielle Website von {esc(title)}</a></p>'
                  f'<section><h2>Quellen</h2><ul>{refs}</ul></section>'
                  +(f'<nav aria-label="Verwandte Porträts"><h2>Weitere Porträts</h2><ul>{related}</ul></nav>' if related else '')
                  +'</article></main>')
            canonical=base+p
            entity=canonical+'#entity'
            publish={'@type':'Organization','name':'Intelligenz Welt','url':base+'/'}
            graph=safe_graph([
              {'@type':'Article','@id':canonical+'#article','headline':title,'description':row['summary'],
               'url':canonical,'mainEntityOfPage':{'@type':'WebPage','@id':canonical},'inLanguage':'de',
               'datePublished':checked,'dateModified':checked,'author':publish,'publisher':publish,
               'about':{'@id':entity},'citation':[url for _,url in row['sources']],
               'isPartOf':{'@id':base+index+'#collection'}},
              {'@type':'Thing','@id':entity,'name':title,'url':row['official']},
              {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i,'name':label,'item':base+url}
                 for i,(label,url) in enumerate((('Intelligenz Welt','/'),(name,index),(title,p)),1)]},
            ])
            if workbook_sd:graph['@graph'].append(workbook_sd)
            write(p,title+' im Porträt',row['summary'],body,graph)
    # Discoverable as static links from main section and the document catalogue.
    if pages:
        sitemap=out/'sitemap.xml'
        if sitemap.exists():
            s=sitemap.read_text(encoding='utf-8')
            pending=[u for u in pages if f'<loc>{u}</loc>' not in s]
            s=s.replace('</urlset>',''.join(f'<url><loc>{u}</loc><lastmod>{lastmod[u]}</lastmod></url>' for u in pending)+'</urlset>',1)
            sitemap.write_text(s,encoding='utf-8')
        inventory=out/'llms.txt'
        if inventory.is_file():
            s=inventory.read_text(encoding='utf-8').rstrip()
            s+='\n\n## KI-Verzeichnisse\n\n'+'\n'.join(f'- [{GROUPS[key]["name"]}]({base}/{key}/): {GROUPS[key]["description"]}' for key,rows in groups.items() if rows)+'\n'
            inventory.write_text(s,encoding='utf-8')
    return pages


def search_docs():
    for key,rows in load().items():
        if not rows: continue
        group=GROUPS[key]
        yield {'t':group['name'],'u':'/'+key+'/','k':'Verzeichnis','d':group['description'],'g':'','x':'','ts':0,'dt':''}
        for row in rows:
            yield {'t':row['name']+' im Porträt','u':item_path(key,row),'k':group['name'],
                   'd':row['summary'],'g':group['sections'][row['category']],
                   'x':' '.join(row[f] for f in ('detail','good_for','limits'))[:6000],'ts':0,'dt':''}
