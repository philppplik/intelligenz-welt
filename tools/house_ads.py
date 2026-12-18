"""Bilingual house campaigns on the two IW homepages.

Render all three motifs together, independently of the studio-managed slots.
The landing pages live on the magazine's origin and carry no ad measurement.
"""
import hashlib
import html
import re
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Motif:
    slug: str
    title: str
    pitch: str
    cta: str
    introduction: str
    links: tuple[tuple[str, str], ...]


MOTIFS = {
    'de': (
        Motif('nachrichten', 'Was ist neu in der KI?', 'Die Meldungen hinter dem Hype.', 'Nachrichten entdecken',
              'Neue Modelle, Produkte und Forschung: Lies, was passiert ist und was sich aus den Quellen tatsächlich ableiten lässt.',
              (('Alle Artikel und Meldungen', '/artikel/'), ('RSS-Feed', '/feed.xml'))),
        Motif('modelle', 'KI-Modelle, kurz erklärt.', 'Wofür sie gedacht sind, wo ihre Grenzen liegen.', 'Modelle entdecken',
              'Was kann ein Modell, wie kommst du dran und was ist Herstellerangabe? In unseren Portraits findest du Fakten, Quellen und Grenzen an einem Ort.',
              (('Alle Modellportraits', '/ki-modelle/'), ('Claude Sonnet 5', '/ki-modelle/claude-sonnet-5/'), ('Gemini 4 Argon', '/ki-modelle/gemini-4-argon/'))),
        Motif('unternehmen', 'Wer baut die KI?', 'Die Firmen und Forschungsteams hinter den Modellen.', 'Unternehmen entdecken',
              'Von OpenAI bis Google DeepMind: Lerne die Teams hinter den Modellen kennen. Die Portraits zeigen, was sie bauen, welche Modelle dazugehören und auf welchen Quellen die Angaben beruhen.',
              (('Alle Unternehmensportraits', '/unternehmen/'), ('OpenAI', '/unternehmen/openai/'), ('Anthropic', '/unternehmen/anthropic/'), ('Google DeepMind', '/unternehmen/google-deepmind/'))),
    ),
    'en': (
        Motif('news', 'What’s new in AI?', 'Read the story behind the headline.', 'Explore AI news',
              'Read our English coverage of AI releases, research and products. See what changed and what the original sources actually say.',
              (('All English articles', '/en/articles/'), ('English RSS feed', '/en/feed.xml'))),
        Motif('model-guide', 'Meet the AI models.', 'What they do and where they fall short.', 'Explore AI models',
              'Read a model profile before trying it. These English profiles cover intended uses, access, vendor claims and what those claims do not tell you.',
              (('GPT-6 Astra', '/en/models/gpt-6-astra/'), ('Claude Sonnet 5', '/en/models/claude-sonnet-5/'), ('Gemini 4 Argon', '/en/models/gemini-4-argon/'))),
        Motif('company-guide', 'Who’s building AI?', 'Get to know the teams behind the models.', 'Explore AI companies',
              'Start with three English company profiles. Read about the teams’ work, the models they build, and the sources for each fact sheet.',
              (('OpenAI', '/en/companies/openai/'), ('Anthropic', '/en/companies/anthropic/'), ('Google DeepMind', '/en/companies/google-deepmind/'))),
    ),
}
COLORS = ('pink', 'yellow', 'blue')
LABELS = {'de': ('Anzeige', 'Eigenwerbung', 'Weiterlesen', 'Zur Startseite'),
          'en': ('Advertisement', 'House ads', 'Start reading', 'Back to the homepage')}
ICONS = (
    '<path d="M5 3h14v18H5zM8 7h8M8 11h8M8 15h5"/>',
    '<path d="m12 2 9 5v10l-9 5-9-5V7zm0 10 9-5M12 12 3 7m9 5v10"/>',
    '<path d="M8 21v-7h8v7M4 21V6l8-4 8 4v15zM9 8h.01M15 8h.01M9 11h.01M15 11h.01"/>',
)
CSS = '''
.iwha{--wash:#fce7f3;--ink:#611344;--accent:#a31368}
.iwha[data-color=yellow]{--wash:#fff1b6;--ink:#523704;--accent:#785305}
.iwha[data-color=blue]{--wash:#e0efff;--ink:#123e69;--accent:#154e91}
.iwha-group{margin:28px 0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.iwha-group>.iwha{min-width:0;margin:0;background:var(--wash);color:var(--ink);border-radius:14px;border:1px solid var(--accent);display:flex;flex-direction:column}
.iwha-card{color:inherit!important;padding:15px;display:flex;flex-direction:column;flex:1;gap:7px;text-decoration:none!important;border-radius:14px;line-height:1.35}
.iwha-card:hover,.iwha-card:focus-visible{box-shadow:inset 0 0 0 2px var(--accent)}
.iwha-card:focus-visible,.iwha-page a:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
.iwha-mark{display:flex;justify-content:space-between;gap:8px;align-items:center;color:var(--ink);font:750 .68rem/1.25 system-ui,sans-serif;letter-spacing:.07em;text-transform:uppercase}
.iwha-icon{width:25px;height:25px;flex:none;display:block;stroke:var(--accent);stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round;fill:none}
.iwha-card strong{font-size:1.1rem;letter-spacing:-.025em;line-height:1.18}
.iwha-pitch,.iwha-cta{font-size:.875rem}
.iwha-cta{padding-top:3px;margin-top:auto;font-weight:700;text-decoration:underline;text-underline-offset:.18em}
@media(max-width:650px){.iwha-group{grid-template-columns:1fr;gap:8px;margin:18px 0}.iwha-card{display:grid;grid-template-columns:minmax(0,1fr) 30px;gap:3px 10px;padding:11px 12px}.iwha-card .iwha-mark{display:contents}.iwha-card .iwha-mark>span{align-self:center;font-size:.66rem;letter-spacing:.07em;text-transform:uppercase}.iwha-card .iwha-icon{grid-column:2;grid-row:1/5;align-self:center}.iwha-card strong,.iwha-pitch,.iwha-cta{grid-column:1}.iwha-card strong{font-size:1rem}.iwha-cta{padding-top:2px}}
.iwha-page{box-sizing:border-box;margin:0;background:#fcfcff;color:#172434;font:16px/1.55 system-ui,sans-serif}
.iwha-page *{box-sizing:border-box}
.iwha-shell{width:min(100% - 32px,820px);margin:auto}
.iwha-page a{color:var(--accent);text-underline-offset:.18em}
.iwha-sitehead{border-bottom:1px solid #e1e5ea;padding:18px 0;color:#172434;font-weight:800}
.iwha-sitehead a{display:inline-block;color:inherit}
.iwha-hero{margin:32px 0 24px;background:var(--wash);color:var(--ink);border:1px solid var(--accent);border-radius:20px;padding:clamp(18px,5vw,50px)}
.iwha-hero .iwha-icon{width:42px;height:42px}
.iwha-hero h1{font-size:clamp(2rem,7vw,4rem);letter-spacing:-.055em;margin:12px 0;line-height:1.04}
.iwha-hero p{max-width:57ch;margin:16px 0 0}
.iwha-next{padding:0 0 28px}.iwha-next h2{font-size:1.2rem;margin-top:0}
.iwha-next ul{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr));gap:8px;list-style:none;padding:0}
.iwha-next a{display:block;border:1px solid #e1e5ea;border-radius:10px;background:#fff;padding:13px;font-weight:720;line-height:1.35}
.iwha-next a:hover{background:var(--wash);border-color:var(--accent)}
.iwha-sitefoot{border-top:1px solid #e1e5ea;padding:16px 0 24px;display:flex;flex-wrap:wrap;gap:8px 20px;font-size:.88rem}
'''.strip()
STYLE = '/assets/iw-house-ads.css?v=' + hashlib.sha256(CSS.encode()).hexdigest()[:12]


def icon(i):
    return '<svg class="iwha-icon" viewBox="0 0 24 24" aria-hidden="true">' + ICONS[i] + '</svg>'


def route(lang, index):
    slug = MOTIFS[lang][index].slug
    return f'/entdecken/{slug}/' if lang == 'de' else f'/en/discover/{slug}/'


def group(lang):
    e = html.escape
    tag, group_label, _, _ = LABELS[lang]
    cards = []
    for i, motif in enumerate(MOTIFS[lang]):
        cards.append(f'<aside class="iwha" data-color="{COLORS[i]}"><a class="iwha-card" href="{route(lang, i)}">'
                     f'<span class="iwha-mark"><span>{e(tag)}</span>{icon(i)}</span>'
                     f'<strong>{e(motif.title)}</strong><span class="iwha-pitch">{e(motif.pitch)}</span>'
                     f'<span class="iwha-cta">{e(motif.cta)} <span aria-hidden="true">→</span></span></a></aside>')
    return f'<section class="iwha-group" lang="{lang}" aria-label="{e(group_label)}">' + ''.join(cards) + '</section>'


def landing(lang, i):
    e = html.escape
    motif = MOTIFS[lang][i]
    color = COLORS[i]
    _, group_label, next_label, back = LABELS[lang]
    base = '/' if lang == 'de' else '/en/'
    legal, privacy = ('Impressum', 'Datenschutz') if lang == 'de' else ('Legal notice (German)', 'Privacy policy (German)')
    next_links = ''.join(f'<li><a href="{e(url, quote=True)}">{e(name)} <span aria-hidden="true">→</span></a></li>'
                         for name, url in motif.links)
    return (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta name="robots" content="noindex,follow"><meta name="description" content="{e(motif.introduction, quote=True)}">'
            f'<title>{e(motif.title)} | Intelligenz Welt</title><link rel="stylesheet" href="{STYLE}">'
            f'</head><body class="iwha iwha-page" data-color="{color}"><header class="iwha-sitehead"><div class="iwha-shell">'
            f'<a href="{base}">Intelligenz Welt</a></div></header><main class="iwha-shell">'
            f'<section class="iwha-hero"><div class="iwha-mark"><span>{e(group_label)}</span>{icon(i)}</div>'
            f'<h1>{e(motif.title)}</h1><p>{e(motif.introduction)}</p></section>'
            f'<section class="iwha-next"><h2>{e(next_label)}</h2><ul>{next_links}</ul></section></main>'
            f'<footer class="iwha-shell iwha-sitefoot"><a href="{base}">{e(back)}</a><a href="/impressum/">{e(legal)}</a>'
            f'<a href="/datenschutz/">{e(privacy)}</a></footer></body></html>')


def insert_home(page, lang):
    if 'class="iwha-group"' in page:
        return page
    if lang == 'de':
        marker = '<section class="mtr"'
        at = page.find(marker)  # after the lead and before the media references
    else:
        # Keep the latest cards and the archive jump ahead of this block.
        # The archive is optional when there are fewer than seven articles.
        archive = re.search(r'<section\b[^>]*\baria-labelledby="en-home-archive"[^>]*>', page)
        portraits = page.find('<h2>Company and model portraits</h2>')
        at = archive.start() if archive else portraits
    if at < 0 or '</head>' not in page:
        raise ValueError(f'Cannot locate the house-ad placement on the {lang} homepage')
    page = page[:at] + group(lang) + page[at:]
    return page.replace('</head>', f'<link rel="stylesheet" href="{STYLE}"></head>', 1)


def build(out):
    out = Path(out)
    # Fail before altering the output if a destination or placement is missing.
    homes = {}
    for lang, motifs in MOTIFS.items():
        home = out / ('index.html' if lang == 'de' else 'en/index.html')
        homes[home] = insert_home(home.read_text(encoding='utf-8'), lang)
        for motif in motifs:
            for _, target in motif.links:
                path = out / target.lstrip('/')
                if target.endswith('/'):
                    path /= 'index.html'
                if not path.is_file():
                    raise ValueError(f'Missing house-ad landing-page link: {target}')
    asset = out / STYLE.split('?')[0].lstrip('/')
    asset.parent.mkdir(parents=True, exist_ok=True)
    asset.write_text(CSS, encoding='utf-8')
    for lang, motifs in MOTIFS.items():
        for i in range(len(motifs)):
            dest = out / route(lang, i).lstrip('/') / 'index.html'
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(landing(lang, i), encoding='utf-8')
    for home, content in homes.items():
        home.write_text(content, encoding='utf-8')
