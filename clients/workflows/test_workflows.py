import copy
from pathlib import Path
import unittest
from unittest.mock import patch

from tanqory_workflows import plan, change, migrate, public_html, compare, decode


class Cases(unittest.TestCase):
    def setUp(self):
        self.a = dict(storeId='store-a', themeId='base', files={'templates/index.json': '{"hero":{"title":"Blue"}}'})
        self.b = dict(storeId='store-a', themeId='draft', files={'templates/index.json': {'hero': {'title': 'Green'}}})
        self.v = dict(organizationId='sandbox', version=dict(themeId='abc', id='old', checksComplete=True, status='CHECKS_PASSED',
                      checks=[dict(key=str(i), status='passed') for i in range(15)]))
        self.w = copy.deepcopy(self.v)
        self.w['version']['id'] = 'next'

    def test_catalog(self):
        a = plan(Path(__file__).with_name('products.csv'), 'THB', 'th')
        self.assertEqual(a['arguments']['products'][0]['variants'][0]['quantity'], 12)

    def test_bad_catalog(self):
        for row in ['a,abc,SKU,1,-1', 'a,abc,SKU,0,1', 'a,abc,SKU,12.00,1\nb,xyz,sku,10,1']:
            with patch('tanqory_workflows.read', return_value='title,handle,sku,price,quantity\n' + row):
                with self.assertRaises(ValueError):
                    plan('example', 'THB', None)

    def test_migrate(self):
        with patch('tanqory_workflows.read', return_value='<h1>Shop</h1><nav><p>x</p></nav><form><p>secret</p></form><script>bad</script><p>a &lt;b&gt;</p><img src="x">'):
            item = migrate('local', 'about', True)
        self.assertEqual(item['arguments'], dict(title='Shop', handle='about', published=False, bodyHtml='<p>a &lt;b&gt;</p>'))
        self.assertEqual(item['audit']['missingAlt'], 1)

    def test_reject_sources(self):
        for url in ('http://example.org', 'https://127.0.0.1/', 'https://user@example.org', 'https://example.org/?a=b', 'https://[::1]'):
            with self.assertRaises(ValueError):
                public_html(url)
        with self.assertRaises(ValueError):
            migrate('unused', 'about', False)

    def test_diff_restore(self):
        args = change(self.a, self.b, self.b)
        self.assertEqual(args['changes']['templates/index.json'][0]['path'], '/hero/title')
        self.assertEqual(args['arguments'], {'themeId': 'draft', 'files': {'templates/index.json': {'hero': {'title': 'Blue'}}}})

    def test_refuse_drift(self):
        for current in (self.a, dict(self.b, storeId='different'), dict(self.b, files=self.a['files'])):
            with self.assertRaises(ValueError):
                change(self.a, self.b, current)

    def test_missing_or_unsafe(self):
        for files in ({'templates/../config.json': {}}, {'templates/extra.json': {}}, {'config/settings.json': []}):
            with self.assertRaises(ValueError):
                change(self.a, dict(self.b, files=files), self.b)
        with self.assertRaises(ValueError):
            decode('{"a":2,"a":1}')

    def test_version_gate(self):
        self.assertTrue(compare(self.v, self.w)['storedChecksPassed'])
        self.w['version']['checks'][1]['status'] = 'failed'
        report = compare(self.v, self.w)
        self.assertEqual(report['blocked'], ['1'])
        self.assertFalse(report['storedChecksPassed'])
        self.w['version']['checks'].pop(1)
        report = compare(self.v, self.w)
        self.assertFalse(report['storedChecksPassed'])
        self.assertEqual(report['missing'], ['1'])

    def test_conflicting_org(self):
        with self.assertRaises(ValueError):
            compare(self.v, dict(self.w, organizationId='wrong'))
        self.w['version']['checks'][1]['key'] = '0'
        with self.assertRaises(ValueError):
            compare(self.v, self.w)


if __name__ == '__main__':
    unittest.main()
