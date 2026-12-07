import importlib.util
import pathlib
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

class TestApiDocsAlias(unittest.TestCase):
    def test_api_v1_directory_hosts_canonical_docs_with_json_links(self):
        base = 'https://intelligenz-welt.de'
        def head_for(_head, title, description, canonical, _kind, **_):
            return '<title>'+title+'</title><link rel="canonical" href="'+canonical+'">'
        articles = types.SimpleNamespace(BASE=base, head_for=head_for)
        with patch.dict(sys.modules, {'articles': articles}):
            spec=importlib.util.spec_from_file_location('api_under_test',pathlib.Path(__file__).with_name('api.py'))
            module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as out:
            module.docs_page(out,'','')
            root=pathlib.Path(out)
            canonical=(root/'api/index.html').read_text(encoding='utf-8')
            alias=(root/'api/v1/index.html').read_text(encoding='utf-8')
            self.assertEqual(canonical,alias)
            self.assertIn('rel="canonical" href="https://intelligenz-welt.de/api/"',alias)
            for name in ('articles','articles-no-overview','latest'):
                self.assertIn('href="/api/v1/'+name+'.json"',alias)

if __name__=='__main__':unittest.main()
