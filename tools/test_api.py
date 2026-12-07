#!/usr/bin/env python3
"""Frozen-contract tests for the partner API v1 payloads (tools/api.py). Run: python3 tools/test_api.py"""
import sys, os, json, datetime, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import api

NOW = datetime.datetime(2026, 12, 7, 12, 0, tzinfo=datetime.timezone(datetime.timedelta(hours=1)))

def art(slug, section, pub):
    return {'slug': slug, 'title': 'T ' + slug, 'dek': 'Dek ' + slug, 'section': section,
            'published': pub, 'modified': pub, 'type': 'news'}

ARTS = [art('b-artikel', 'analyse', '2026-12-07T10:00:00+01:00'),
        art('a-ueberblick', 'ueberblick', '2026-12-07T11:00:00+01:00'),
        art('c-artikel', 'modelle', '2026-12-07T09:00:00+01:00')]

class PayloadTest(unittest.TestCase):
    def test_fields_frozen(self):
        p = api.check(api.payload(ARTS, NOW))
        self.assertEqual(p['version'], '1')
        self.assertEqual(p['count'], 3)
        for e in p['articles']:
            self.assertEqual(list(e.keys()), api.FIELDS)
            self.assertTrue(e['id'].startswith('iw:'))
            self.assertTrue(e['url'].startswith('https://intelligenz-welt.de/artikel/'))
            self.assertTrue(e['image'].startswith('https://'))
            self.assertEqual(e['source'], 'Intelligenz Welt')
    def test_kind_mapping(self):
        p = api.payload(ARTS, NOW)
        kinds = {e['id']: e['kind'] for e in p['articles']}
        self.assertEqual(kinds['iw:a-ueberblick'], 'ueberblick')
        self.assertEqual(kinds['iw:b-artikel'], 'artikel')
    def test_contract_rejects_field_change(self):
        p = api.payload(ARTS, NOW)
        p['articles'][0]['extra'] = 'x'
        self.assertRaises(AssertionError, api.check, p)

if __name__ == '__main__': unittest.main()
