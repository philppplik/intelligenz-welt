"""Public RSS documentation and script-free, build-time HTML widgets."""
from base64 import b64encode
from datetime import timezone
from email.utils import parsedate_to_datetime
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree

PATH = '/embed-rss-feed/'
LOGO_PATH = '/assets/branding/favicon-48.png'
FEEDS = {
    'de': ('/feed.xml', 'Deutsch', 'Aktuelle KI-Schlagzeilen mit Originalquellen sowie Beiträge von Intelligenz Welt.'),
    'en': ('/en/feed.xml', 'English', 'Selected company and model profiles in English. This feed is not a translation of the German news feed.'),
}
DOC_STYLE = """
.iw-rss-doc {max-width:980px;padding-bottom:24px}
.iw-rss-doc section {margin:28px 0}
.iw-rss-doc h2 {margin-top:0}
.iw-rss-doc .feed-grid {display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
.iw-rss-doc .feed-card {min-width:0;background:var(--soft);border-radius:16px;padding:20px;margin:0}
.iw-rss-doc code {overflow-wrap:anywhere;font-size:.92em}
.iw-rss-doc pre {white-space:pre-wrap;overflow-wrap:anywhere;background:#12243e;color:#edf5ff;border-radius:12px;padding:14px;font:14px/1.6 ui-monospace,monospace}
.iw-rss-doc a {color:var(--ac);text-decoration:underline;text-underline-offset:.18em}
.iw-rss-doc iframe {border:1px solid var(--line);border-radius:14px;width:100%;height:430px}
@media(max-width:680px){.iw-rss-doc .feed-grid{grid-template-columns:1fr}}
"""
WIDGET_STYLE = """
:root{color-scheme:light dark;--bg:#fff;--fg:#132443;--mut:#415776;--line:#dce7f3;--accent:#1258a0}
@media(prefers-color-scheme:dark){:root{--bg:#111b2c;--fg:#eff5ff;--mut:#c1d0e7;--line:#384a64;--accent:#a9d2ff}}
*{box-sizing:border-box}body{margin:0;padding:16px 18px;font:14px/1.5 system-ui,sans-serif;background:var(--bg);color:var(--fg)}
header{display:flex;align-items:center;gap:10px}header img{width:32px;height:32px;flex:none}h1{font-size:19px;margin:0 0 2px;letter-spacing:-.02em}a{color:inherit;text-underline-offset:.19em;overflow-wrap:anywhere}
a:hover,a:focus-visible{color:var(--accent)}p{margin:0}ul{list-style:none;padding:0;margin:10px 0 0}
li{padding:10px 0;border-top:1px solid var(--line)}li a{font-weight:620}.meta{font-size:12px;color:var(--mut);margin-top:3px}
"""

def snippet(base, lang):
    title = {'de':'KI-News von Intelligenz Welt','en':'AI profiles from Intelligenz Welt'}[lang]
    return (f'<iframe src="{base}{PATH}{lang}/"\n'
            f'  title="{title}"\n'
            '  loading="lazy" referrerpolicy="no-referrer"\n'
            '  sandbox="allow-popups allow-popups-to-escape-sandbox"\n'
            '  style="width: 100%; height: 430px; border: 0;">\n</iframe>')


def add_docs(page, out, base):
    cards = []
    for lang, (feed, name, description) in FEEDS.items():
        cards.append(f'<section class="feed-card" lang="{lang}"><h2>{name}</h2><p>{escape(description)}</p>'
                     f'<p><a href="{feed}"><code>{base}{feed}</code></a></p>'
                     f'<p><a href="{PATH}{lang}/">'+('Widget öffnen' if lang=='de' else 'Open widget')+'</a></p></section>')
    intro = 'Binde KI-Schlagzeilen auf Deutsch oder ausgewählte KI-Porträts auf Englisch in deine Website ein.'
    body = (f'<main class="art iw-rss-doc"><h1>RSS-Feed einbetten</h1><p>{intro}</p>'
            '<div class="feed-grid">'+''.join(cards)+'</div>'
            '<section><h2>Feed-Adresse für Reader und CMS</h2>'
            '<p>Kopiere die XML-Adresse in deinen RSS-Reader oder in ein RSS- bzw. Feed-Modul deines CMS. Die XML-Adresse liefert Daten, aber kein fertiges Design. Behalte beim Anzeigen den Link zur Originalquelle und die Quellenangabe bei. Der Feed ist keine pauschale Lizenz zur Übernahme ganzer Beiträge oder Bilder.</p></section>'
            '<section><h2>Widget per HTML einbauen</h2>'
            '<p>Kopiere den passenden Code in einen HTML-Block. Das Widget zeigt bis zu fünf Einträge mit Links. Passe die Höhe nach Bedarf an. Wenn dein CMS iframes blockiert, nutze stattdessen sein RSS-Modul oder verlinke den Feed. Falls deine Website eine Content Security Policy verwendet, muss sie <code>https://intelligenz-welt.de</code> in <code>frame-src</code> zulassen.</p>'
            '<h3>Deutsch</h3><pre tabindex="0"><code>'+escape(snippet(base,'de'))+'</code></pre>'
            '<h3 lang="en">English</h3><pre tabindex="0"><code>'+escape(snippet(base,'en'))+'</code></pre>'
            '<p>Das Widget kommt ohne Skripte und Tracking aus. Beim Einbetten lädt der Browser trotzdem eine Seite von Intelligenz Welt; wenn du das vermeiden willst, binde stattdessen einen normalen Link ein.</p>'
            '<h3>Vorschau</h3><iframe src="/embed-rss-feed/de/" title="Vorschau: KI-News von Intelligenz Welt" loading="lazy" '
            'referrerpolicy="no-referrer" sandbox="allow-popups allow-popups-to-escape-sandbox"></iframe></section>'
            '<section lang="en"><h2>Quick start</h2><p>Paste the English XML URL into a feed reader or CMS RSS block. To show a ready-made list on your site, paste the English iframe snippet into an HTML block. The English feed contains selected profiles, not the German news stream.</p></section></main>')
    url = page(PATH, 'RSS-Feed einbetten (DE/EN) | Intelligenz Welt', intro, body, {
        '@context':'https://schema.org','@type':'WebPage','name':'RSS-Feed einbetten (DE/EN)','url':base+PATH,'description':intro,'inLanguage':'de',
    })
    f = Path(out)/'embed-rss-feed/index.html'
    f.write_text(f.read_text(encoding='utf-8').replace('</head>', '<style>'+DOC_STYLE+'</style></head>', 1), encoding='utf-8')
    return url


def allowed(url):
    try:
        u = urlsplit(url)
        return u.scheme == 'https' and u.hostname and not u.username and not u.password
    except ValueError:
        return False


def add_channel_image(path, base):
    raw = path.read_text(encoding='utf-8')
    root = ElementTree.fromstring(raw)
    channel = root.find('channel')
    if channel is None:
        raise ValueError(f'RSS channel missing in {path.name}')
    if channel.find('image') is None:
        if '</language>' not in raw:
            raise ValueError(f'RSS language missing in {path.name}')
        title = escape(channel.findtext('title') or 'Intelligenz Welt')
        website = escape(channel.findtext('link') or base)
        image = f'<image><url>{base}{LOGO_PATH}</url><title>{title}</title><link>{website}</link><width>48</width><height>48</height></image>'
        # Keep the existing XML feed and namespace prefixes byte-for-byte, apart from the channel image.
        path.write_text(raw.replace('</language>', '</language>'+image, 1), encoding='utf-8')
    return root


def write_widgets(out, base):
    out = Path(out)
    logo = b64encode((out/LOGO_PATH.lstrip('/')).read_bytes()).decode('ascii')
    for lang, (feed, _, _) in FEEDS.items():
        root = add_channel_image(out/feed.lstrip('/'), base)
        items = []
        seen = set()
        for item in root.findall('./channel/item'):
            title = (item.findtext('title') or '').strip()
            url = (item.findtext('link') or '').strip()
            if not title or not allowed(url) or url in seen:
                continue
            seen.add(url)
            source = (item.findtext('source') or urlsplit(url).hostname).strip()
            date = ''
            ts = 0
            try:
                parsed = parsedate_to_datetime(item.findtext('pubDate') or '')
                ts = (parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)).timestamp()
                dt = parsed.date()
                date = ' · <time datetime="'+dt.isoformat()+'">'+dt.strftime('%d.%m.%Y' if lang=='de' else '%Y-%m-%d')+'</time>'
            except (ValueError,TypeError,OverflowError):
                pass
            items.append((ts,f'<li><a href="{escape(url)}" target="_blank" rel="noopener noreferrer">{escape(title)}</a><p class="meta">{escape(source)}{date}</p></li>'))
        items = [fragment for _,fragment in sorted(items,key=lambda row:row[0], reverse=True)[:5]]
        title = 'KI-News von Intelligenz Welt' if lang=='de' else 'AI profiles from Intelligenz Welt'
        if not items:
            items.append('<li>'+('Derzeit keine Einträge' if lang=='de' else 'No entries at the moment')+'</li>')
        path = out/'embed-rss-feed'/lang/'index.html'
        path.parent.mkdir(parents=True,exist_ok=True)
        page = (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
                '<meta name="robots" content="noindex,follow"><meta name="referrer" content="no-referrer">'
                """<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">"""
                f'<title>{title}</title><style>{WIDGET_STYLE}</style></head><body><main><header><img src="data:image/png;base64,{logo}" alt="" width="32" height="32"><div><h1>{title}</h1>'
                f'<p class="meta"><a href="{base}{feed}" target="_blank" rel="noopener noreferrer">RSS ({lang.upper()})</a></p></div></header><ul>'
                +''.join(items)+'</ul></main></body></html>')
        path.write_text(page,encoding='utf-8')
