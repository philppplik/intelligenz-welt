#!/usr/bin/env python3
"""Erzeugt die Uebersichtsseite aller Personen-Portraits (content/articles/ki-personen-alle-portraets.json).
Scannt content/articles/*-portraet.json (Slug endet auf -portraet), sortiert nach Titel, verlinkt jede Seite.
Aufruf: python3 tools/iw_person_index.py  (vor dem Build, nach dem Mergen neuer Portraets)."""
import json, glob, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'content', 'articles', 'ki-personen-alle-portraets.json')
items = []
for f in glob.glob(os.path.join(ROOT, 'content', 'articles', '*-portraet.json')):
    d = json.load(open(f, encoding='utf-8'))
    items.append((re.split(r':\s', d['title'])[0], d['slug'], d['dek']))
items.sort(key=lambda x: x[0].lower())
n = len(items)
def tidy(t, dek):
    dek = re.sub(r'^Porträt( von)?:?\s*', '', dek)
    first = t.split(' ')[0]
    if dek.startswith(t + ':'): dek = dek[len(t) + 1:].strip()
    return dek[:1].upper() + dek[1:]
lines = ['**[%s](/artikel/%s/)**: %s' % (t, s, tidy(t, dek)) for t, s, dek in items]
body = [{'t': 'p', 'x': '**Kurz gesagt:** Hier sind alle %d Personen-Porträts von Intelligenz Welt auf einer Seite, mit Link zu jedem Porträt: KI-Forschende, Gründer, Ethik- und Sicherheitsstimmen sowie Creator und Erklärer aus Deutschland und der Welt. Jedes Porträt nennt seine Quellen und nutzt eine KI-generierte Symbolgrafik statt eines Fotos.' % n},
        {'t': 'h2', 'x': 'Alle Porträts von A bis Z'}, {'t': 'ul', 'items': lines},
        {'t': 'h2', 'x': 'Transparenz und Einordnung'},
        {'t': 'p', 'x': 'Die Porträts fassen öffentlich belegte Angaben zusammen und enthalten keine erfundenen Zitate. Die Liste wächst. Fehlt jemand oder stimmt etwas nicht, schreibt uns über die Seite Korrekturen.'}]
art = {'slug': 'ki-personen-alle-portraets', 'lang': 'de', 'section': 'analyse', 'type': 'explainer',
       'title': 'KI-Köpfe von A bis Z: Alle %d Porträts im Überblick' % n,
       'dek': 'Alle %d Personen-Porträts von Intelligenz Welt in einer Liste: KI-Forschende, Gründer, Ethik-Stimmen und Creator mit Links zu jedem Porträt.' % n,
       'published': '2026-12-10T09:15:00+01:00', 'modified': '2026-12-10T09:15:00+01:00', 'author': 'philipp-paulik',
       'tags': ['KI-Porträts', 'KI-Personen', 'Übersicht', 'KI-Forschung', 'Creator'],
       'key_takeaways': ['%d Porträts mit Quellen, jedes einzeln verlinkt.' % n, 'Von Forschenden über Gründer bis zu Creatorn.', 'Titelbilder sind KI-generierte Symbolgrafiken.'],
       'hero': {'alt': 'KI-generierte Grafik: viele dunkle, gesichtslose Silhouetten vor einem Netzwerk aus Linien und Punkten', 'caption': 'Symbolgrafik, KI-generiert (Intelligenz Welt). Zeigt keine reale Person.', 'ai_generated': True, 'credit': 'KI-generiert (Intelligenz Welt)'},
       'body': body,
       'faq': [{'q': 'Welche Porträts gibt es bei Intelligenz Welt?', 'a': 'Porträts von KI-Forschenden, Gründern, Ethik- und Sicherheitsstimmen sowie Creatorn. Diese Seite listet alle %d.' % n},
               {'q': 'Woher stammen die Angaben?', 'a': 'Aus den am Ende jedes Porträts genannten Quellen, vor allem Wikipedia und offiziellen Seiten.'}],
       'sources': [{'title': 'Intelligenz Welt: Quellen und Faktencheck', 'publisher': 'intelligenz-welt.de', 'url': 'https://intelligenz-welt.de/quellen/', 'accessed': '2026-12-10'}],
       'limitations': 'Die Liste wird beim Build aus allen Porträt-Artikeln erzeugt und kann daher kürzer oder länger sein als angekündigt.',
       'related': [s for _, s, _ in items[:3]]}
json.dump(art, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(n, 'Eintraege ->', OUT)
