#!/usr/bin/env python3
"""Final pass: IW editorial redesign stylesheet + source-pill icons.

Runs after the footer and ad passes so the redesign sheet is the last stylesheet in
the head and wins over the older blocks. Usage: iw_redesign.py OUT
"""
import hashlib
import pathlib
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent


def main(out):
    out = pathlib.Path(out)
    css = (HERE / 'iw_redesign.css').read_bytes()
    name = 'iw-redesign-%s.css' % hashlib.sha256(css).hexdigest()[:12]
    (out / 'assets').mkdir(exist_ok=True)
    (out / 'assets' / name).write_bytes(css)

    icons = HERE / 'quellen-icons'
    if icons.is_dir():
        shutil.copytree(icons, out / 'assets' / 'quellen', dirs_exist_ok=True)

    link = '<link rel="stylesheet" href="/assets/%s">' % name
    n = 0
    for f in out.rglob('*.html'):
        t = f.read_text(encoding='utf-8')
        if '</head>' not in t or '/assets/iw-redesign-' in t:
            continue
        f.write_text(t.replace('</head>', link + '</head>', 1), encoding='utf-8')
        n += 1
    print('iw redesign: %s, %d pages' % (name, n))


if __name__ == '__main__':
    main(sys.argv[1])
