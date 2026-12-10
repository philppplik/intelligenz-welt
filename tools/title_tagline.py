"""Post-build: Marken-Tagline in Seitentiteln. 'X | Intelligenz Welt' -> 'X | Intelligenz Welt - KI-Nachrichten', nur wenn der Titel dann <= 60 Zeichen bleibt."""
import os, re, sys
OLD = ' | Intelligenz Welt'
NEW = OLD + ' - KI-Nachrichten'
RX = re.compile(r'<title>([^<]*)</title>')
HOME_OLD = 'Intelligenz Welt: KI-News, Modell-Radar und Artikel'
HOME_NEW = 'Intelligenz Welt - KI-Nachrichten, Modell-Radar und Artikel'
def home(out):
    p = os.path.join(out, 'index.html')
    if not os.path.exists(p):
        return
    h = open(p, encoding='utf-8').read()
    h = h.replace('<title>' + HOME_OLD + '</title>', '<title>' + HOME_NEW + '</title>', 1)
    h = h.replace('og:title" content="' + HOME_OLD + '"', 'og:title" content="' + HOME_NEW + '"', 1)
    h = h.replace('"@type": "NewsMediaOrganization", "name": "Intelligenz Welt"', '"@type": "NewsMediaOrganization", "@id": "https://intelligenz-welt.de/#org", "name": "Intelligenz Welt"', 1)
    h = h.replace('"publisher": {"@type": "Organization", "name": "Intelligenz Welt"}', '"publisher": {"@id": "https://intelligenz-welt.de/#org"}', 1)
    open(p, 'w', encoding='utf-8').write(h)
def run(out):
    home(out)
    n = 0
    for root, dirs, files in os.walk(out):
        if os.path.relpath(root, out).split(os.sep)[0] in ('en', 'guides', 'assets'):
            continue
        if 'index.html' not in files:
            continue
        p = os.path.join(root, 'index.html')
        try:
            h = open(p, encoding='utf-8').read()
        except Exception:
            continue
        if '<html lang="de"' not in h[:200]:
            continue
        m = RX.search(h)
        if not m:
            continue
        t = m.group(1)
        if not t.endswith(OLD) or 'noindex' in h[:3000] or len(t) + len(NEW) - len(OLD) > 60:
            continue
        open(p, 'w', encoding='utf-8').write(h[:m.start(1)] + t + ' - KI-Nachrichten' + h[m.end(1):])
        n += 1
    print('title_tagline: %d titles' % n)
if __name__ == '__main__':
    run(sys.argv[1] if len(sys.argv) > 1 else 'site/out')
