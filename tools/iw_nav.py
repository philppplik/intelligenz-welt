#!/usr/bin/env python3
"""Intelligenz Welt: Hauptnavigation als Portal-Menue (Dropdown "Modelle", "Mehr"), laeuft als letzter Header-Schritt.
Ersetzt <nav class="menu"> in allen HTML-Seiten, setzt den aktiven Punkt, zeigt "Tools" nur wenn /tools/ gebaut wurde.
Usage: python3 tools/iw_nav.py <out-dir>   (stdlib only)"""
import os, re, sys, glob, html

CSS = ('<style id="iw-nav-css">.menu{gap:24px}.menu .dd{position:relative}.menu .dd>button,.menu a.l,.menu .dd>a{font:inherit;font-size:14px;font-weight:500;color:var(--mut);background:none;border:0;padding:0;cursor:pointer}'
       '.menu .dd>button:after{content:"";display:inline-block;width:6px;height:6px;margin-left:7px;border-right:2px solid currentColor;border-bottom:2px solid currentColor;transform:translateY(-3px) rotate(45deg)}'
       '.menu .dd>button:hover,.menu .dd:focus-within>button,.menu a.l:hover,.menu a.act,.menu .dd.act>button{color:var(--fg)}.menu a.act,.menu .dd.act>button{box-shadow:0 2px 0 var(--ac);padding-bottom:4px}'
       '.menu .sub{display:none;position:absolute;top:100%;left:-14px;min-width:270px;padding:8px;margin-top:10px;background:#fff;border:1px solid var(--line);border-radius:12px;box-shadow:0 14px 40px rgba(15,23,42,.14)}'
       '.menu .sub:before{content:"";position:absolute;left:0;right:0;top:-12px;height:12px}'
       '.menu .dd:hover .sub,.menu .dd:focus-within .sub{display:block}.menu .sub a{display:block;padding:9px 12px;border-radius:8px;font-size:14px;font-weight:500;color:var(--fg)}.menu .sub a small{display:block;font-size:12px;color:var(--mut);font-weight:400}.menu .sub a:hover{background:var(--soft);color:var(--ac)}'
       '@media(max-width:800px){.menu.open{max-height:calc(100vh - 72px);max-height:calc(100dvh - 72px);overflow-y:auto;overscroll-behavior:contain;-webkit-overflow-scrolling:touch}.menu .dd>button{display:block;width:100%;text-align:left;padding:13px 0;font-size:16px;border-bottom:1px solid var(--line);cursor:default}.menu .dd>button:after{display:none}.menu .sub{display:block;position:static;border:0;box-shadow:none;margin:0;padding:0 0 6px 14px;min-width:0}.menu .sub:before{display:none}.menu .sub a{padding:10px 0;font-size:15px;color:var(--mut);border-bottom:1px solid var(--line);border-radius:0}.menu .sub a small{display:none}.menu a.act,.menu .dd.act>button{box-shadow:none;color:var(--ac)}}</style>')

PORTRAITS = [('/artikel/ki-personen-alle-portraets/', 'Experten und Kreatoren', 'Alle Personen-Porträts'), ('/unternehmen/', 'Unternehmen', 'Anbieter im Profil'), ('/ki-modelle/', 'KI-Modelle', 'Steckbriefe und Portraits'),
             ('/ki-plattformen/', 'KI-Plattformen', 'Dienste im Porträt'), ('/ki-benchmarks/', 'KI-Analysen & Benchmarks', 'Messwerte einordnen')]
MEHR = [('/wissen/', 'Wissen', 'Grundlagen erklaert'), ('/glossar/', 'Glossar', 'KI-Begriffe von A bis Z'), ('/berichte/', 'Tagesausgabe (PDF)', 'Kostenlos, jeden Tag'), ('/rubriken/', 'Rubriken', 'Alle Themen'),
        ('/ueber-uns/', 'Über uns', 'Wer macht das hier'), ('/redaktion/', 'Redaktion', 'Grundsätze und KI-Einsatz'), ('/presse/', 'Presse', 'Pressekits und Logos')]

def build(path, has_tools, existing):
    def act(h): return path == h or (h != '/' and path.startswith(h))
    def a(h, t, cls=''):
        c = ('l ' + cls).strip() + (' act' if act(h) else '')
        return '<a class="%s" href="%s"%s>%s</a>' % (c, h, ' aria-current="page"' if path == h else '', t)
    def dd(label, items):
        on = any(act(h) for h, _, _ in items)
        return '<div class="dd%s"><button type="button" aria-haspopup="true">%s</button><div class="sub">%s</div></div>' % (' act' if on else '', label, ''.join('<a href="%s"%s>%s<small>%s</small></a>' % (h, ' aria-current="page"' if path == h else '', html.escape(t), html.escape(s)) for h, t, s in items if h in existing))
    parts = [a('/news/', 'KI-News'), a('/artikel/', 'Artikel'), a('/technik/', 'Technik'), a('/modelle/', 'Modell-Radar'), dd('Portraits', PORTRAITS)]
    if has_tools: parts.append(a('/tools/', 'Tools'))
    parts += [dd('Mehr', MEHR), '<a class="l" href="/suche/">Suche</a>']
    return '<nav class="menu" id="menu" aria-label="Hauptnavigation">' + ''.join(parts) + '</nav>'

def apply(out):
    has_tools = os.path.exists(os.path.join(out, 'tools', 'index.html'))
    existing = {'/' + os.path.relpath(os.path.dirname(f), out).replace(os.sep, '/') + '/' for f in glob.glob(os.path.join(out, '*', 'index.html')) + glob.glob(os.path.join(out, 'artikel', '*', 'index.html'))}
    n = 0
    for f in glob.glob(os.path.join(out, '**', '*.html'), recursive=True):
        t = open(f, encoding='utf-8', errors='ignore').read()
        m = re.search(r'<nav class="menu"[^>]*>.*?</nav>', t, re.S)
        if not m: continue
        rel = os.path.relpath(f, out).replace(os.sep, '/')
        path = '/' + rel[:-len('index.html')] if rel.endswith('index.html') else '/' + rel
        if path.startswith('/en/'): continue
        t = t[:m.start()] + build(path, has_tools, existing) + t[m.end():]
        if 'iw-nav-css' not in t: t = t.replace('</head>', CSS + '</head>', 1)
        open(f, 'w', encoding='utf-8').write(t); n += 1
    print('iw_nav: %d pages' % n)

if __name__ == '__main__': apply(sys.argv[1])
