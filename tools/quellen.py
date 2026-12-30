"""Static source pills: publisher favicon + name + evidence number.

Ported from the KI-Fachblatt citation renderer. Works on the markup the IW article
renderer already emits (`<sup class="cr"><a id="crN-K" href="#qN">N</a></sup>` and
`<li id="qN"><a href="https://…">…</a>`), so no editorial change is needed.
Usage: from quellen import install; html = install(html, article['sources'])
"""
import os
from functools import lru_cache
from html import escape
from pathlib import Path
import re
from urllib.parse import urlsplit

ICON_DIR = Path(os.path.dirname(os.path.abspath(__file__))) / 'quellen-icons'

NAMES = {
    'arxiv.org': 'arXiv', 'huggingface.co': 'Hugging Face', 'github.com': 'GitHub',
    'openai.com': 'OpenAI', 'anthropic.com': 'Anthropic', 'ai.google.dev': 'Google AI',
    'blog.google': 'Google', 'research.google': 'Google Research', 'deepmind.google': 'Google DeepMind',
    'genai.owasp.org': 'OWASP', 'heise.de': 'heise', 'crfm.stanford.edu': 'Stanford CRFM',
    'techcrunch.com': 'TechCrunch', 'ai.meta.com': 'Meta AI', 'dev.meta.ai': 'Meta',
    'en.wikipedia.org': 'Wikipedia', 'wikipedia.org': 'Wikipedia', 'openrouter.ai': 'OpenRouter',
    'theverge.com': 'The Verge', 'venturebeat.com': 'VentureBeat', 'reuters.com': 'Reuters',
    'nvidia.com': 'NVIDIA', 'microsoft.com': 'Microsoft', 'meta.com': 'Meta', 'x.ai': 'xAI',
    'mistral.ai': 'Mistral AI', 'cohere.com': 'Cohere', 'together.ai': 'Together AI',
    'groq.com': 'Groq', 'aws.amazon.com': 'AWS', 'cloud.google.com': 'Google Cloud',
    'learn.microsoft.com': 'Microsoft Learn', 'developer.nvidia.com': 'NVIDIA Developer',
    'nature.com': 'Nature', 'science.org': 'Science', 'ieee.org': 'IEEE', 'acm.org': 'ACM',
    'springer.com': 'Springer', 'link.springer.com': 'Springer', 'sciencedirect.com': 'Elsevier',
    'doi.org': 'DOI', 'youtube.com': 'YouTube', 'reddit.com': 'Reddit', 'medium.com': 'Medium',
}
ICONS = {f.stem for f in ICON_DIR.glob('*.svg')} if ICON_DIR.is_dir() else set()
CITE = re.compile(r'<sup(?: class="cr")?>\s*\[?<a (?:id="cr\d+-\d+" )?href="#q\d+"[^>]*>.*?</sup>')
LINK = re.compile(r'<a (?:id="(cr\d+-\d+)" )?href="#q(\d+)"[^>]*>.*?</a>')


@lru_cache(maxsize=2048)
def label(url, publisher=''):
    host = (urlsplit(url).hostname or '').removeprefix('www.')
    name = NAMES.get(host)
    if not name:
        name = publisher if 1 < len(publisher) <= 23 and publisher != 'Primärquelle' else host
    key = host
    if key not in ICONS and key.endswith('.github.io'):
        key = 'github.com'
    if key not in ICONS:
        key = max((h for h in ICONS if host.endswith('.' + h)), key=len, default=host)
    return name, key


def site(url, publisher=''):
    name, key = label(url, publisher)
    icon = (f'<img src="/assets/quellen/{key}.svg" width="16" height="16" alt="{escape(name)}" loading="lazy" decoding="async">'
            if key in ICONS else f'<i aria-hidden="true">{escape(name[:1].upper())}</i>')
    return f'{icon}<span>{escape(name)}</span>'


def _strip_prefix(title, name):
    """Drop a publisher name that opens the title, tolerating hyphens and underscores."""
    norm, idx = [], []
    for i, ch in enumerate(title):
        n = ' ' if ch in ' _-' else ch.lower()
        if n == ' ' and (not norm or norm[-1] == ' '):
            continue
        norm.append(n); idx.append(i)
    ntitle = ''.join(norm)
    nname = re.sub(r' +', ' ', ''.join(' ' if c in ' _-' else c.lower() for c in name))
    if not nname or not ntitle.startswith(nname):
        return None
    rest = re.sub(r'^\s*[:\u2013\u2014-]?\s*', '', title[idx[len(nname) - 1] + 1:], count=1)
    return rest if len(rest) > 3 else None


def pill(url, title, publisher='', number='', anchor=None, number_link=True):
    """A source pill. In the text it is a jump mark to the source list, in the list it links out.

    The evidence number rides along in both places: in the text it jumps to the source entry,
    in the source list it is a plain marker, so the list keeps the same look as the text.
    """
    if not url.startswith('https://'):
        raise ValueError('Quellenlink benötigt HTTPS')
    prefix = f' id="{anchor}"' if anchor else ''
    body = site(url, publisher)
    if number and number_link:
        return (f'<span class="source-pill"{prefix}><a href="#q{number}" '
                f'aria-label="Zum Beleg {number} im Quellenverzeichnis" title="{escape(title)}">'
                f'{body}<span class="source-no">{number}</span></a></span>')
    if number:
        return (f'<span class="source-pill"{prefix}><a href="{escape(url)}" rel="external noopener" '
                f'title="{escape(title)}">{body}</a><span class="source-no">{number}</span></span>')
    return (f'<span class="source-pill"{prefix}><a href="{escape(url)}" rel="external noopener" '
            f'title="{escape(title)}">{body}</a></span>')


def install(text, sources):
    """Replace plain [n] citations with pills and prefix every source-list entry."""
    def group(match):
        links = []
        for anchor, num in LINK.findall(match[0]):
            if not 0 < int(num) <= len(sources):
                return match[0]
            s = sources[int(num) - 1]
            try:
                links.append(pill(s['url'], s['title'], s.get('publisher', ''), num, anchor))
            except ValueError:
                return match[0]
        return ' '.join(links)

    text = CITE.sub(group, text)

    def ref(match):
        try:
            s = sources[int(match[1]) - 1]
        except (ValueError, IndexError):
            return match[0]
        name = label(s['url'], s.get('publisher', ''))[0]
        opening, title, closing = match[2], match[3], match[4]
        # The pill already names the publisher: drop the same name from the visible title.
        if len(name) > 2:
            trimmed = _strip_prefix(title, name)
            if trimmed:
                title = trimmed
        return '<li id="q%s">%s %s%s%s' % (match[1], pill(s['url'], s['title'], s.get('publisher', ''),
                                                            number=match[1], number_link=False),
                                            opening, title, closing)

    return re.sub(r'<li id="q(\d+)">(?=<a href="https://)(<a href="https://[^"]+"[^>]*>)(.*?)(</a>)', ref, text)
