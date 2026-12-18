import json
import subprocess
import unittest
from pathlib import Path
from collections import Counter
from connections.synthetic import *
from packages.contracts.contracts import check, build

class Contracts(unittest.TestCase):
    def test_parity(self):
        root=Path('packages/contracts')
        self.assertEqual(build(),json.loads((root/'v1.json').read_text()))
        cases=json.loads((root/'vectors.json').read_text())
        py=list(map(check,cases))
        self.assertEqual(py,json.loads(subprocess.check_output(['node',root/'check.mts'])))
        self.assertEqual([x is None for x in py],[True,False,True,False,False]*11)
        self.assertTrue(check([dict(cases[0][0],extra=float('nan'))]))

    def test_plugins(self):
        ex=json.loads(Path('examples/corridor.json').read_text())
        reg=Registry()
        install(reg,ex['cells'])
        with self.assertRaises(ValueError): reg.install(layer('trade','network'),None)
        with self.assertRaises(ValueError): reg.install(dict(layer('rare','survey'),sensitivity='private'),None)
        reg.install(dict(layer('counts','raster'),sensitivity='derived-counts'),None)
        self.assertEqual(reg.modules['counts'][0]['sensitivity'],'derived-counts')
        for key,target in [('check','mask'),('effort','birds'),('exposure','trade')]:
            batch=join(reg,key,'flood',target,'demo')
            self.assertEqual(sum(r['type']=='Edge' for r in batch),5)
            self.assertTrue(any(r['type']=='Gap' for r in batch))
        sums=Counter()
        for row in batch:
            if row['type']=='Edge':
                m=row['metrics']
                sums[m['category']]+=m['m']
                self.assertIsNone(m['closure'])
        self.assertEqual(sums,ex['expected'])
        reg.install(layer('old','survey','2000-01-01T00:00:00Z'),lambda: [])
        self.assertEqual(join(reg,'effort','flood','old','past')[0]['reason'],'temporal')
        reg.install(layer('dup','survey'),lambda:[('0',1),('0',1)])
        self.assertEqual(sum(e.get('status')=='matched' for e in join(reg,'effort','flood','dup','dedup')),1)
        before=json.dumps(reg.history)
        for key in reversed(list(reg.modules)): reg.remove(key)
        self.assertEqual(before,json.dumps(reg.history))
