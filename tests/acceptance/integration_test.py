import json
import unittest
from pathlib import Path
from pipeline.publish.demo import make
from packages.contracts.contracts import check
from packages.registry.registry import Registry
from packages.connections.engine import join
from connections.synthetic import install

class Integrated(unittest.TestCase):
    def test_offline_bundle(self):
        payload=Path('apps/web/data.js').read_text().removeprefix('const atlas=')
        data=json.loads(payload)
        self.assertEqual(data,make())
        self.assertTrue(data['synthetic'])
        self.assertIsNone(check(data['edges']))
        for p in data['passes']:
            cells=[data['classes'][k] for k in p['cells']]
            self.assertEqual(len(cells),1584)
            self.assertEqual(sum(p['summary']['states'].values()),len(cells))
            self.assertEqual(sum(r['raw'][0:2]==[1,0] for r in cells),p['summary']['excluded_zero'])
            for r in cells:
                if r['state']=='observed_dry':
                    self.assertEqual(r['raw'],[0,0,0,1])
        self.assertFalse(any(token in payload.lower() for token in
                             ('latitude','longitude','authorization','password','https://')))
        for edge in data['edges']:
            if edge['type']=='Edge':
                self.assertIn('No mortality',edge['limits'])
                self.assertIsNone((edge['metrics'] or {}).get('closure'))

    def test_retired_rule(self):
        reg=Registry()
        install(reg,['unresolved']*5)
        join(reg,'effort','flood','birds','run')
        old=json.loads(json.dumps(reg.history))
        reg.remove('transect')
        reg.remove('effort')
        batch=join(reg,'effort','flood','birds','next')
        self.assertEqual(reg.history[:len(old)],old)
        self.assertEqual(len(batch),2)
        edge,card=batch
        self.assertEqual(edge['id'],'next.effort.unavailable')
        self.assertEqual(edge['status'],'unavailable')
        self.assertEqual(edge['reason'],'missing_module')
        self.assertIsNone(edge['numerator'])
        self.assertIsNone(edge['denominator'])
        self.assertEqual(edge['anchor'],'unavailable')
        self.assertIn('No mortality',edge['limits'])
        self.assertEqual(card['id'],'gap.'+edge['id'])
        self.assertEqual(card['status'],'unavailable')
        self.assertEqual(card['facet'],'relational')
        self.assertEqual(card['subjectRef'],edge['id'])
        self.assertEqual(card['next'],'Document the missing link')
        self.assertIn('no comparison',card['impact'])
        self.assertEqual(card['time'],'2024-06-29T11:56:51Z')
        self.assertIsNone(check(batch+old))
