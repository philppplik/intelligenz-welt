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
    if mapping.is_file():
        overrides = json.loads(mapping.read_text(encoding='utf-8'))
        assets = json.loads((ROOT / 'content/portrait-logos/manifest.json').read_text(encoding='utf-8'))
        companies = {row['slug']: row for row in data['companies']}
        for slug, mark in overrides.items():
            if slug not in companies or mark.get('asset') not in assets or not mark.get('label'):
                raise ValueError(f'Unresolved company logo: {slug}')
            companies[slug]['logo'] = mark
        for model in data['models']:
            if not (model.get('logo') or {}).get('asset') and model['company'] in overrides:
                mark = overrides[model['company']]
                model['logo'] = {
                    'asset': mark['asset'],
                    'label': companies[model['company']]['name'] + ': Anbieterlogo, kein eigenständiges Modelllogo',
                }
    illustrations = ROOT / 'content/model-illustration-map.json'
    if illustrations.is_file():
        marks = json.loads(illustrations.read_text(encoding='utf-8'))
        assets = json.loads((ROOT / 'content/portrait-logos/manifest.json').read_text(encoding='utf-8'))
        if not set(marks).issubset({row['slug'] for row in data['models']}):
            raise ValueError('Illustration attached to an unknown model')
        for model in data['models']:
            mark = marks.get(model['slug'])
            if not mark or (model.get('logo') or {}).get('asset'):
                continue
            if assets.get(mark.get('asset'), {}).get('kind') != 'editorial':
                raise ValueError('Model illustration missing from asset manifest')
            model['logo'] = mark
    company_art = ROOT / 'content/company-illustration-map.json'
    if company_art.is_file():
        marks = json.loads(company_art.read_text(encoding='utf-8'))
        assets = json.loads((ROOT / 'content/portrait-logos/manifest.json').read_text(encoding='utf-8'))
        if not set(marks).issubset({row['slug'] for row in data['companies']}):
            raise ValueError('Illustration attached to an unknown company')
        for company in data['companies']:
            mark = marks.get(company['slug'])
            if not mark or (company.get('logo') or {}).get('asset'):
                continue
            if assets.get(mark.get('asset'), {}).get('kind') != 'editorial-company':
                raise ValueError('Company illustration missing from asset manifest')
            company['logo'] = mark
    return data
