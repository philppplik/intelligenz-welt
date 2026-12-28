#!/usr/bin/env python3
"""Reciprocal hreflang links for the German and English hubs.

The English pilot writes alternates for the pages it owns itself. The hub pairs
below are produced by different renderers (site/build.py, tools/articles.py,
tools/en_articles.py), so this pass links them once, idempotently, after both
sides exist. Pages without a counterpart keep a single language.

Usage: python3 tools/iw_hreflang.py OUT
"""
import pathlib
import sys

BASE = 'https://intelligenz-welt.de'
PAIRS = [('/', '/en/'), ('/artikel/', '/en/articles/')]


def block(de, en):
    return ('<link rel="alternate" hreflang="de" href="%s%s">'
            '<link rel="alternate" hreflang="en" href="%s%s">'
            '<link rel="alternate" hreflang="x-default" href="%s%s">'
            % (BASE, de, BASE, en, BASE, de))


def target(out, path):
    rel = path.strip('/')
    return out / rel / 'index.html' if rel else out / 'index.html'


def inject(file, tags):
    if not file.is_file():
        return False
    text = file.read_text(encoding='utf-8')
    if 'hreflang="x-default"' in text or '</head>' not in text:
        return False
    file.write_text(text.replace('</head>', tags + '</head>', 1), encoding='utf-8')
    return True


def main(out):
    out = pathlib.Path(out)
    changed = []
    for de, en in PAIRS:
        tags = block(de, en)
        for path in (de, en):
            if inject(target(out, path), tags):
                changed.append(path)
    print('IW hreflang: %d hub pages linked%s' % (len(changed), (': ' + ', '.join(changed)) if changed else ''))


if __name__ == '__main__':
    main(sys.argv[1])
