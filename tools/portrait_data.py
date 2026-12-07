"""Load reviewed portrait additions without rewriting the existing catalog."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_portraits():
    data = json.loads((ROOT / 'content/portraits.json').read_text(encoding='utf-8'))
    for path in sorted((ROOT / 'content/portrait-additions').glob('*.json')):
        addon = json.loads(path.read_text(encoding='utf-8'))
        assert addon['schema_version'] == data['schema_version'], path
        for key, source in addon['sources'].items():
            if key in data['sources'] and source != data['sources'][key]:
                raise ValueError(f'Portrait source collision: {key}')
            data['sources'][key] = source
        for group in ('companies', 'models'):
            rows = addon.get(group, [])
            reserved = {row['slug'] for row in data[group]}
            for row in rows:
                if row['slug'] in reserved:
                    raise ValueError(f'Portrait slug collision: {group}:{row["slug"]}')
                reserved.add(row['slug'])
            data[group].extend(rows)
    mapping = ROOT / 'content/portrait-logo-map.json'
    assets = json.loads((ROOT / 'content/portrait-logos/manifest.json').read_text(encoding='utf-8'))
    companies = {row['slug']: row for row in data['companies']}
    if mapping.is_file():
        for slug, mark in json.loads(mapping.read_text(encoding='utf-8')).items():
            if slug not in companies or mark.get('asset') not in assets or not mark.get('label'):
                raise ValueError(f'Unresolved company logo: {slug}')
            companies[slug]['logo'] = mark

    def sourced_mark(row):
        mark = row.get('logo') or {}
        asset = assets.get(mark.get('asset'))
        return mark if asset and asset.get('kind') not in {'editorial', 'editorial-company'} else None

    for company in companies.values():
        company['logo'] = sourced_mark(company)
    for model in data['models']:
        company = companies[model['company']]
        mark = sourced_mark(model)
        if not mark and company['logo']:
            mark = {
                'asset': company['logo']['asset'],
                'label': company['name'] + ': Anbieterlogo, kein eigenständiges Modelllogo',
            }
        model['logo'] = mark
    return data
