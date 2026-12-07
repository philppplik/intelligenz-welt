#!/usr/bin/env python3
"""Intelligenz Welt: reproducible local Ollama text comparison. Python 3, stdlib only."""
import argparse
import csv
import json
import platform
import re
import statistics
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

MODELS = {
    'qwen3:4b-q4_K_M': True,
    'qwen3:8b-q4_K_M': True,
    'gemma3:4b-it-q4_K_M': False,
    'qwen3:14b-q4_K_M': True,
}
PROMPTS = {
    'briefing': 'Fasse dieses fiktive Briefing in drei Stichpunkten zusammen. Übernimm Datum und Namen unverändert. Fehlende Angaben bitte als nicht genannt markieren. Briefing: Mira erstellt bis zum 18. März zwei Entwürfe. Jonas prüft beide am 19. März. Die Freigabe ist noch offen.',
    'extraktion': 'Lies nur diesen fiktiven Text: „Die Werkstatt Blau öffnet am 12. April. Der Eintritt kostet 8 Euro. Es gibt keine Information zur Uhrzeit.“ Antworte ausschließlich mit einem JSON-Objekt mit genau diesen Schlüsseln: `datum`, `preis_eur`, `uhrzeit`. Schreibe das Datum als Text, den Preis als Zahl und setze für eine fehlende Uhrzeit den JSON-Wert null. Keine Codezäune.',
    'redaktion': 'Schreibe aus dem folgenden fiktiven Hinweis eine sachliche Meldung auf Deutsch mit genau zwei Sätzen und höchstens 45 Wörtern. Behaupte nur, was im Hinweis steht. Hinweis: Der Stadtteiltreff Nord verlegt den Termin vom 5. auf den 12. Juni. Der Ort bleibt die Aula. Zum Grund gibt es keine Auskunft.',
}
# Direct loopback only; do not honor environment proxy variables or HTTP redirects.
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
BASE = 'http://127.0.0.1:11434'
OPTIONS = {'num_ctx': 4096, 'temperature': 0, 'seed': 42, 'num_predict': 256}
NS = 1_000_000_000

def request(route, payload=None):
    data = None if payload is None else json.dumps(payload).encode('utf-8')
    return OPENER.open(urllib.request.Request(BASE + route, data=data,
                                             headers={'Content-Type': 'application/json'}),
                       timeout=240)

def read_json(route):
    with request(route) as response:
        return json.load(response)

def model_payload(model):
    options = dict(OPTIONS)
    return {
        'model': model, 'messages': [], 'options': options,
        'keep_alive': '10m', 'stream': True,
        **({'think': False} if MODELS[model] else {}),
    }

def query(model, prompt):
    data = model_payload(model)
    data['messages'] = [{'role': 'user', 'content': prompt}]
    start = time.perf_counter()
    first = None
    engine = None
    pieces = []
    with request('/api/chat', data) as response:
        for line in response:
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get('error'):
                raise ValueError(row['error'])
            chunk = row.get('message', {}).get('content', '')
            if chunk:
                pieces.append(chunk)
                if first is None and chunk.strip():
                    first = time.perf_counter() - start
            if row.get('done'):
                engine = row
                break
    end = time.perf_counter() - start
    if not engine or first is None:
        raise ValueError('Keine vollständige sichtbare Modellantwort erhalten.')
    def secs(name):
        return round(engine[name] / NS, 5) if name in engine else None
    duration = engine.get('eval_duration', 0)
    count = engine.get('eval_count', 0)
    return {
        'first_text_s': round(first, 5), 'elapsed_s': round(end, 5), 'load_s': secs('load_duration'),
        'prompt_eval_s': secs('prompt_eval_duration'),
        'prompt_tokens': engine.get('prompt_eval_count'), 'output_tokens': engine.get('eval_count'),
        'output_tok_per_s': round(count * NS / duration, 4) if count and duration else None,
        'done_reason': engine.get('done_reason'), 'answer': ''.join(pieces),
    }

def measure_model(model, installed, repeats):
    active = read_json('/api/ps')['models']
    if active:
        raise ValueError('Ollama enthält geladene Modelle. Beende erst offene Modell-Chats und entlade deine Vergleichsmodelle selbst.')
    rows = []
    try:
        # First call includes runtime loading, but filesystem caches are not forcibly cleared.
        cold = query(model, PROMPTS['briefing'])
        snapshot = next((r for r in read_json('/api/ps')['models']
                         if r.get('digest') == installed['digest']), None)
        if not snapshot or snapshot.get('context_length') != OPTIONS['num_ctx']:
            raise ValueError('Der geladene Digest oder der bestätigte Kontext stimmt nicht. Bitte Ollama aktualisieren und die Einstellungen prüfen.')
        metadata = {'model': model, 'digest': installed['digest'],
                    'size_bytes_api_snapshot': snapshot.get('size'), 'size_vram_bytes_api_snapshot': snapshot.get('size_vram'),
                    'context_tokens': snapshot['context_length']}
        rows.append(dict(metadata, scenario='briefing', run=0, phase='load-included', **cold))
        for name, prompt in PROMPTS.items():
            for i in range(repeats):
                row = query(model, prompt)
                rows.append(dict(metadata, scenario=name, run=i + 1, phase='warm', **row))
        return rows
    finally:
        try:
            with request('/api/chat', {'model': model, 'messages': [], 'keep_alive': 0, 'stream': False}) as response:
                response.read()
        except (OSError, ValueError):
            print('Hinweis: Modell ggf. manuell entladen: ollama stop ' + model, file=sys.stderr)

def summarize(rows):
    results = []
    for model in dict.fromkeys(r['model'] for r in rows):
        for name in PROMPTS:
            subset = [r for r in rows if r['model'] == model and r['scenario'] == name and r['phase'] == 'warm']
            if not subset:
                continue
            metrics = {k: statistics.median(values) if (values := [r[k] for r in subset if r[k] is not None]) else None
                       for k in ('first_text_s', 'elapsed_s', 'output_tok_per_s')}
            results.append(dict(model=model, scenario=name, repeats=len(subset), **metrics))
    return results

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('models', metavar='MODELLTAG', nargs='+')
    parser.add_argument('--repeats', type=int, default=3, choices=range(1, 11))
    parser.add_argument('--out', type=Path, default=Path('iw-lokal-messung'))
    args = parser.parse_args()
    args.models = list(dict.fromkeys(args.models))
    for model in args.models:
        if model not in MODELS:
            parser.error('Erlaubte Modell-Tags: ' + ', '.join(MODELS))
    try:
        versions = read_json('/api/version')
        tags = {r['name']: r for r in read_json('/api/tags')['models']
                if re.fullmatch(r'(?:sha256:)?[0-9a-f]{64}', r.get('digest', '')) and not r.get('remote_model') and not r.get('remote_host')}
        for model in args.models:
            if model not in tags:
                raise ValueError('Nicht lokal verfügbar: ' + model + '. Zuerst explizit mit ollama pull herunterladen.')
        args.out.mkdir(exist_ok=False)
        rows = []
        for model in args.models:
            rows.extend(measure_model(model, tags[model], args.repeats))
            raw = {'benchmark_version': 1, 'ollama': versions['version'], 'platform': platform.platform(),
                   'machine': platform.machine(), 'options': OPTIONS, 'prompts': PROMPTS,
                   'warm_medians': summarize(rows), 'rows': rows}
            (args.out / 'messung.json').write_text(json.dumps(raw, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
            with (args.out / 'messung.csv').open('w', encoding='utf-8-sig', newline='') as csv_out:
                writer = csv.DictWriter(csv_out, fieldnames=[k for k in rows[0] if k != 'answer'], extrasaction='ignore', delimiter=';')
                writer.writeheader()
                writer.writerows(rows)
        print('Gespeichert: ' + str(args.out / 'messung.json') + ' und ' + str(args.out / 'messung.csv'))
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f'Messung abgebrochen: {error}\n')

if __name__ == '__main__':
    main()
