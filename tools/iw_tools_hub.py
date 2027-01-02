"""Tools-Hub /tools/: ordnet die vorhandenen, quellengeprueften KI-Plattform-Porträts (/ki-plattformen/) in sechs Einsatzbereiche.
Keine neuen Aussagen: Titel, Kurzbeschreibung und Link kommen unveraendert aus content/iw-directories. Laeuft nach iw_platform_directory.emit."""
import html, json, hashlib
from pathlib import Path
from iw_platform_directory import checked_date, format_date
from iw_platform_directory import load, marker, _logo_map, item_path, esc

CATS = [
 ('coding', 'Coding und App-Bau', 'Von der Idee zur lauffähigen App: Coding-Assistenten, App-Builder und Design-zu-Code.',
  'lovable bolt-new v0 replit-agent cursor windsurf github-copilot openhands base44 bubble-ai flutterflow-ai google-stitch figma-make framer-ai webflow-ai claude-code openai-codex opencode'),
 ('agenten', 'Agenten und Automatisierung', 'Workflows, Agenten-Baukästen und Dienste, die Aufgaben selbstständig abarbeiten.',
  'langflow dify flowise n8n-ai pipedream zapier make manus genspark lindy gumloop relevance-ai openclaw'),
 ('bild', 'Bild und Design', 'Bildgenerierung, Upscaling und kreative Studios.',
  'higgsfield envato-ai krea magnific midjourney leonardo-ai adobe-firefly bfl-dev-playground canva-magic-studio ideogram openfini'),
 ('video-audio', 'Video und Audio', 'KI-Clips, Avatare, Schnitt, Stimme und Musik.',
  'google-flow runway luma-dream-machine pika elevenlabs-studio descript heygen synthesia captions invideo-ai capcut veed opusclip suno kling-ai'),
 ('daten', 'Recherche und Daten', 'KI-Suche, Quellenarbeit und Literaturrecherche mit Belegen.',
  'perplexity you-com kagi-assistant duck-ai elicit consensus scispace gemini-notebook exa comet'),
 ('produktiv', 'Produktivität und Assistenz', 'Allzweck-Assistenten und Arbeitsumgebungen für den Alltag.',
  'chatgpt claude gemini-app microsoft-copilot poe mistral-vibe-chat notion-ai kimi-assistant google-labs granola wispr-flow'),
]
HUB_CSS = ('.iwt-chips{display:flex;flex-wrap:wrap;gap:8px;margin:22px 0 4px}.iwt-chips a{font-size:13px;font-weight:600;padding:7px 14px;border:1px solid var(--line);border-radius:99px;background:#fff}'
           '.iwt-chips a:hover{background:var(--ac);border-color:var(--ac);color:#fff}.iwt-chips b{opacity:.6;font-weight:600;margin-left:4px}.iwt-cat{margin-top:38px;scroll-margin-top:85px}'
           '.iwt-cat h2{margin:0 0 4px;font-size:24px;letter-spacing:-.02em}.iwt-cat>p{margin:0 0 16px;color:var(--mut)}.iwt-note{margin-top:42px;padding:18px 20px;background:var(--soft);border-radius:12px;color:var(--mut);font-size:14px}')

def emit(page, out, base):
    out = Path(out)
    groups = load(); rows = {r['slug']: r for r in groups['ki-plattformen']}; imgs = _logo_map()
    latest = max(checked_date(r) for r in rows.values())
    mapped = [s for c in CATS for s in c[3].split()]
    missing = set(rows) - set(mapped); dup = {s for s in mapped if mapped.count(s) > 1}; unknown = set(mapped) - set(rows)
    if missing or dup or unknown: raise ValueError('tools hub mapping: missing %s dup %s unknown %s' % (sorted(missing), sorted(dup), sorted(unknown)))
    chips = ''.join('<a href="#%s">%s<b>%d</b></a>' % (k, esc(t), len(s.split())) for k, t, d, s in CATS)
    secs = ''
    items = []
    for k, t, d, s in CATS:
        cards = ''
        for slug in s.split():
            r = rows[slug]
            cards += '<article class="iwd-card">%s<h3><a href="%s">%s</a></h3><p>%s</p></article>' % (marker(r, imgs), item_path('ki-plattformen', r), esc(r['name']), esc(r['summary']))
            items.append({'@type': 'ListItem', 'position': len(items) + 1, 'name': r['name'], 'url': base + item_path('ki-plattformen', r)})
        secs += '<section class="iwt-cat" id="%s"><h2>%s</h2><p>%s</p><div class="iwd-grid">%s</div></section>' % (k, esc(t), esc(d), cards)
    desc = 'KI-Tools nach Einsatzbereich: Coding, Agenten, Bild, Video und Audio, Recherche und Produktivität. Jedes Tool im Porträt mit Quellen, Stärken und Grenzen.'
    body = ('<main class="w iwd iwd-index">' + '<div class="hero"><h1>KI-Tools</h1><p>' + esc(desc) + '</p></div>' + '<nav class="iwt-chips" aria-label="Einsatzbereiche">' + chips + '</nav>' + secs +
            '<p class="iwt-note">Alle Porträts nennen ihre Quellen und ihr Prüfdatum. Letzte Ergänzung des Verzeichnisses: %s. Preise und Funktionen ändern sich schnell, maßgeblich ist immer die offizielle Seite des Anbieters. '
            'Die vollständige Liste steht unter <a href="/ki-plattformen/">KI-Plattformen</a>, Messwerte unter <a href="/ki-benchmarks/">Analysen und Benchmarks</a>.</p></main>' % format_date(latest))
    from iw_local_fit import PATH as fit_path
    body = body.replace('<nav class="iwt-chips"', '<p><a href="'+fit_path+'">Welche KI läuft lokal? RAM- und VRAM-Rechner</a></p><nav class="iwt-chips"',1)
    ld = {'@context': 'https://schema.org', '@graph': [{'@type': 'CollectionPage', '@id': base + '/tools/verzeichnis/#collection', 'name': 'KI-Tools', 'description': desc, 'url': base + '/tools/verzeichnis/', 'inLanguage': 'de', 'dateModified': latest,
          'mainEntity': {'@type': 'ItemList', 'numberOfItems': len(items), 'itemListElement': items}}]}
    css_name = 'tools-hub-%s.css' % hashlib.sha256(HUB_CSS.encode()).hexdigest()[:12]
    (out / 'assets').mkdir(exist_ok=True); (out / 'assets' / css_name).write_text(HUB_CSS, encoding='utf-8')
    dircss = next((p.name for p in (out / 'assets').glob('directory-*.css')), None)
    url = page('/tools/verzeichnis/', 'KI-Tools nach Einsatzbereich | Intelligenz Welt', desc, body, ld)
    f = out / 'tools' / 'verzeichnis' / 'index.html'
    links = ('<link rel="stylesheet" href="/assets/%s">' % dircss if dircss else '') + '<link rel="stylesheet" href="/assets/%s">' % css_name
    f.write_text(f.read_text(encoding='utf-8').replace('</head>', links + '</head>', 1), encoding='utf-8')
    sm = out / 'sitemap.xml'
    if sm.exists():
        s = sm.read_text(encoding='utf-8')
        if '<loc>%s</loc>' % url not in s:
            sm.write_text(s.replace('</urlset>', '<url><loc>%s</loc><lastmod>%s</lastmod></url></urlset>' % (url, latest), 1), encoding='utf-8')
    return [url]
