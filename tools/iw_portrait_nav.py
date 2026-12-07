"""Install IW's shared portrait disclosure in finished HTML headers."""

import hashlib
from html import escape
from pathlib import Path
import re

LINKS = (
    ("/unternehmen/", "Unternehmen"),
    ("/ki-modelle/", "KI-Modelle"),
    ("/ki-plattformen/", "KI-Plattformen"),
    ("/ki-benchmarks/", "KI-Analysen & Benchmarks"),
)

# Limit the replacement to the site's primary header, not to article/table links.
PRIMARY = re.compile(r'<header\b[^>]*>.*?</header\s*>', re.S | re.I)
MENU = re.compile(r'(<nav\b(?=[^>]*\bid=["\']menu["\'])[^>]*>)(.*?)(</nav\s*>)', re.S | re.I)
OLD = re.compile(r'<a\b(?=[^>]*\bclass=["\'][^"\']*\bp-nav\b)[^>]*>\s*Portraits\s*</a\s*>', re.I)
NEWS = re.compile(r'<a\b(?=[^>]*\bhref=["\']/news/["\'])[^>]*>\s*KI-News\s*</a\s*>', re.I)

CSS = """
#menu .iw-portraits{position:relative;min-inline-size:0;margin:0}
#menu .iw-portraits-summary{display:flex;align-items:center;gap:6px;list-style:none;cursor:pointer;color:var(--mut,#64748b);font-size:14px;line-height:1.6;font-weight:500;white-space:nowrap;min-block-size:44px}
#menu .iw-portraits-summary::-webkit-details-marker{display:none}
#menu .iw-portraits-summary::marker{content:""}
#menu .iw-portraits-summary:hover,#menu .iw-portraits[open]>.iw-portraits-summary{color:var(--fg,#0f172a)}
#menu .iw-portraits-summary svg{flex:none}
#menu .iw-portraits[open]>.iw-portraits-summary svg{transform:rotate(180deg)}
#menu .iw-portraits-summary:focus-visible,#menu .iw-portraits-list a:focus-visible{outline:2px solid var(--ac,#1d6bc0);outline-offset:-2px;border-radius:6px}
#menu .iw-portraits-panel{position:absolute;inset-block-start:100%;inset-inline-start:0;min-inline-size:232px;max-inline-size:min(286px,calc(100vw - 32px));padding-block-start:7px;z-index:2}
#menu .iw-portraits-list{margin:0;padding:6px;list-style:none;background:var(--bg,#fff);border:1px solid var(--line,#e2e8f0);border-radius:11px;box-shadow:0 12px 30px rgba(15,23,42,.14)}
#menu .iw-portraits-list a{display:flex;align-items:center;min-block-size:44px;padding:8px 11px;border-radius:6px;color:var(--fg,#0f172a);font-size:14px;line-height:1.35;overflow-wrap:anywhere}
#menu .iw-portraits-list a:hover,#menu .iw-portraits-list a:focus-visible,#menu .iw-portraits-list a[aria-current="page"]{color:var(--acd,#093a6a);background:var(--soft,#f1f5f9)}
@media (min-width:801px) and (max-width:980px){
  header .nav:has(#menu .iw-portraits),#menu:has(.iw-portraits){gap:clamp(8px,1.3vw,16px)}
}
@media (max-width:800px){
  #menu .iw-portraits{border-bottom:1px solid var(--line,#e2e8f0)}
  #menu .iw-portraits-summary{justify-content:space-between;font-size:16px;min-block-size:52px;padding:0 1px}
  #menu .iw-portraits-panel{position:static;min-inline-size:0;max-inline-size:none;padding:0 0 8px}
  #menu .iw-portraits-list{background:var(--soft,#f1f5f9);border:0;box-shadow:none;padding:4px}
  #menu .iw-portraits-list a:hover,#menu .iw-portraits-list a:focus-visible,#menu .iw-portraits-list a[aria-current="page"]{background:var(--bg,#fff)}
  #menu.open:has(.iw-portraits){max-block-size:calc(100dvh - 60px);overflow-y:auto;overscroll-behavior:contain}
}
"""

JS = """
(() => {
  const box = document.querySelector('#menu .iw-portraits');
  if (!box) return;
  const summary = box.querySelector('summary');
  const panel = box.querySelector('.iw-portraits-panel');
  const nav = box.closest('nav');
  const desktop = matchMedia('(min-width:801px) and (any-hover:hover) and (any-pointer:fine)');
  let pinned = false;
  let hover = false;
  let closeTimer;
  function close(restore = false) {
    clearTimeout(closeTimer);
    pinned = false;
    hover = false;
    box.open = false;
    if (restore) summary.focus();
  }
  box.addEventListener('pointerenter', event => {
    if (!desktop.matches || event.pointerType !== 'mouse') return;
    clearTimeout(closeTimer);
    hover = true;
    box.open = true;
  });
  box.addEventListener('pointerleave', event => {
    if (!desktop.matches || event.pointerType !== 'mouse') return;
    hover = false;
    // Keep the panel stable while crossing to its links or tabbing within it.
    closeTimer = setTimeout(() => {
      if (!hover && !pinned && !panel.contains(document.activeElement)) close();
    }, 140);
  });
  summary.addEventListener('click', event => {
    event.preventDefault();
    clearTimeout(closeTimer);
    // Hover-open is transient. A pointer click pins it; a second click closes.
    if (event.detail > 0 && hover && box.open && !pinned) {
      pinned = true;
      return;
    }
    if (box.open) close();
    else {
      pinned = true;
      box.open = true;
    }
  });
  document.addEventListener('keydown', event => {
    if (event.key !== 'Escape' || !box.open || event.defaultPrevented) return;
    event.preventDefault();
    // Handle the nested disclosure before the existing mobile burger's Escape.
    event.stopPropagation();
    close(box.contains(document.activeElement));
  }, true);
  document.addEventListener('pointerdown', event => {
    if (box.open && !box.contains(event.target)) close();
  });
  box.addEventListener('focusout', event => {
    if (!event.relatedTarget || !box.contains(event.relatedTarget)) close();
  });
  const burger = document.querySelector('.burger[aria-controls="menu"]');
  if (burger) burger.addEventListener('click', () => {
    if (!nav.classList.contains('open')) close();
  });
  desktop.addEventListener('change', () => close());
})();
"""


def markup(route):
    links = ''.join(
        '<li><a href="%s"%s>%s</a></li>' %
        (url, ' aria-current="page"' if route == url else '', escape(label))
        for url, label in LINKS
    )
    return ('<details class="iw-portraits"><summary class="iw-portraits-summary">'
            'Portraits<svg aria-hidden="true" focusable="false" width="12" height="12" '
            'viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.5" '
            'stroke-linecap="round" stroke-linejoin="round"><path d="m2.5 4.5 3.5 3.5 3.5-3.5"/>'
            '</svg></summary><div class="iw-portraits-panel"><ul class="iw-portraits-list">'
            + links + '</ul></div></details>')


def add_nav(text, route):
    header = PRIMARY.search(text)
    if not header:
        return text
    menu = MENU.search(header[0])
    if not menu or 'class="iw-portraits"' in menu[2]:
        return text
    current = menu[2]
    nav = markup(route)
    if OLD.search(current):
        updated = OLD.sub(nav, current, count=1)
    else:
        updated = NEWS.sub(lambda item: item[0] + nav, current, count=1)
        if updated == current:
            return text
    start, end = menu.span(2)
    result = text[:header.start() + start] + updated + text[header.start() + end:]
    css_ver = hashlib.sha256(CSS.encode()).hexdigest()[:12]
    js_ver = hashlib.sha256(JS.encode()).hexdigest()[:12]
    assets = (f'<link rel="stylesheet" href="/assets/portrait-nav.css?v={css_ver}">'
              f'<script src="/assets/portrait-nav.js?v={js_ver}" defer></script>')
    return result.replace('</head>', assets + '</head>', 1)


def apply(out):
    root = Path(out)
    assets = root / 'assets'
    assets.mkdir(exist_ok=True)
    (assets / 'portrait-nav.css').write_text(CSS, encoding='utf-8')
    (assets / 'portrait-nav.js').write_text(JS, encoding='utf-8')
    count = 0
    for target in root.rglob('*.html'):
        rel = target.relative_to(root)
        if rel.parts[0] in ('assets', 'portrait-pdf', 'guides'):
            continue
        folder = '/'.join(rel.parts[:-1])
        route = ('/' + folder + '/' if folder else '/') if target.name == 'index.html' else '/' + rel.as_posix()
        text = target.read_text(encoding='utf-8')
        update = add_nav(text, route)
        if text != update:
            target.write_text(update, encoding='utf-8')
            count += 1
    print(f'portrait navigation: {count} headers')
