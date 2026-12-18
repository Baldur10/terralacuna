import csv
import itertools
import unittest
from contextlib import ExitStack
from rasterio.io import MemoryFile
from rasterio.transform import from_origin
from pipeline.observations.science import *

class Science(unittest.TestCase):
    def test_table(self):
        with open('examples/beki-truth-table.csv') as f:
            oracle = {(int(e),int(fl),int(w)):(None if s=='null' else s,r)
                      for e,fl,w,s,r in list(csv.reader(f))[1:]}
        self.assertEqual(set(oracle),set(itertools.product([0,1,255],repeat=3)))
        for k,v in oracle.items():
            self.assertEqual(classify(*k),v)
        self.assertEqual(classify(N,N,N,0)[0],'not_acquired')
        self.assertIsNone(classify(0,0,0,0)[0])
        self.assertIsNone(classify(0,2,0)[0])

    def test_rasters(self):
        with ExitStack() as ctx:
            def band(x,shift=0,masked=False):
                mem = ctx.enter_context(MemoryFile())
                ds = ctx.enter_context(mem.open(driver='GTiff',width=2,height=1,count=1,
                    dtype='uint8',nodata=255,crs='EPSG:32646',transform=from_origin(500000+shift,3000000,20,20)))
                ds.write(np.array([[x,x]],dtype='uint8'),1)
                if masked:
                    ds.write_mask(np.array([[0,255]],dtype='uint8'))
                return ds
            z,o,n = band(0),band(1),band(N)
            def run(*sets):
                return list(mosaic([(str(i),str(i),s) for i,s in sets],o,('2020',o)))
            a,b = (1,[z,z,n]),(2,[z,n,z])
            self.assertEqual(run(a,b),run(b,a))
            self.assertIsNone(run(a,b)[0]['state'])
            self.assertEqual(run((1,[z,z,z]),(2,[z,o,o]))[0]['reason'],'overlap_conflict')
            rows = run((1,[z,z,band(0,masked=True)]))
            self.assertIsNone(rows[0]['state'])
            self.assertEqual(rows[1]['state'],'observed_dry')
            self.assertEqual(rows[1]['reference']['value'],1)
            with self.assertRaises(ValueError):
                run((1,[z,z,band(0,10)]))
            self.assertIsNone(audit([])['fraction'])
            self.assertEqual(audit(rows)['zeros'],2)

    def test_display(self):
        rows = [dict(cell=divmod(i,5),state=s) for i,s in enumerate('a'*9+'b'*8+'c'*8+'ab')]
        x,y = display(rows)
        self.assertEqual((x['mode'],x['n'],y['mode'],y['n']),('a',25,'mixed',2))
