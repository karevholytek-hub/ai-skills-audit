import unittest
from scripts.local_agent_core import LocalIndex, select_model


def row(i, text, v=None, scope='A'):
    return dict(id=i, scope=scope, source='fixture.xlsx', locator='Sheet1!A1', revision='v1', text=text, embedding=v)


class RetrievalTests(unittest.TestCase):
    def setUp(self):
        self.idx = LocalIndex('A', [row('AX-100', 'насос AX-100 230000 RUB', [1,0]), row('AX-101', 'двигатель AX-101 2000 EUR', [0,1]), row('X', 'перекачивающее устройство', [0.9,0.1])], 'fixture-v1')
        self.addCleanup(self.idx.close)

    def test_exact(self):
        self.assertEqual(self.idx.search('anything', exact_id='AX-100')[0]['id'], 'AX-100')
        self.assertEqual(self.idx.search('AX', exact_id='AX'), [])

    def test_lexical_and_provenance(self):
        self.assertEqual(self.idx.search('230000')[0]['locator'], 'Sheet1!A1')
        self.assertEqual(self.idx.search('230000')[0]['id'], 'AX-100')
        self.assertEqual(self.idx.search('несуществующее'), [])

    def test_hybrid(self):
        result = self.idx.search('насос', embedding=[1,0], embedding_id='fixture-v1')
        self.assertEqual(result[0]['id'], 'AX-100')
        self.assertIn('X', [r['id'] for r in result])

    def test_wrong_embedding(self):
        for v, model in [([1], 'fixture-v1'), ([1,0], 'other'), ([0,0], 'fixture-v1'), ([float('nan'),1], 'fixture-v1')]:
            with self.assertRaises(ValueError):
                self.idx.search('x', embedding=v, embedding_id=model)

    def test_scope_and_duplicates(self):
        for rows in [[row('1','secret',scope='B')], [row('1','a'),row('1','b')]]:
            with self.assertRaises(ValueError):
                LocalIndex('A', rows)

    def test_query_syntax_is_data(self):
        self.idx.search('" OR * NEAR( )')
        self.assertEqual(self.idx.search(''), [])
        with self.assertRaises(ValueError):
            self.idx.search('x', limit=-1)


class RouterTests(unittest.TestCase):
    def setUp(self):
        self.local = dict(id='local', kind='local', qualified=True, evidence='synthetic profile', capabilities=['tools'], data_classes=['private'], ram_mib=4000, vram_mib=6000, context=4096, priority=2)
        self.cloud = dict(self.local, id='cloud', kind='cloud', priority=0, data_classes=['public'])
        self.args = dict(capability='tools', data_class='private', ram_mib=8000, vram_mib=8000, context=2048)

    def test_local(self):
        self.assertEqual(select_model([self.cloud,self.local], **self.args), 'local')

    def test_no_unqualified(self):
        for change in [dict(qualified=False), dict(evidence=''), dict(vram_mib=9000), dict(context=512), dict(capabilities=['chat']), dict(ram_mib=-1), dict(vram_mib=True)]:
            self.assertIsNone(select_model([dict(self.local, **change)], **self.args))

    def test_cloud_policy(self):
        self.assertIsNone(select_model([self.cloud], **self.args, allow_cloud=True))
        public = dict(self.args, data_class='public')
        self.assertIsNone(select_model([self.cloud], **public))
        self.assertEqual(select_model([self.cloud], **public, allow_cloud=True), 'cloud')

    def test_local_preference(self):
        public = dict(self.args, data_class='public')
        self.assertEqual(select_model([self.cloud,dict(self.local,data_classes=['public'])], **public, allow_cloud=True), 'local')


if __name__ == '__main__':
    unittest.main()
