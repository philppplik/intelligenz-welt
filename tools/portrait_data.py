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
    return data
