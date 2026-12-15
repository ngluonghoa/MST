from dataclasses import replace
import unittest
from scripts import mst_product_cache1674 as p
from test_mst_product_cache_1674 import fixture
from test_mst_product_cache_1675 import args

class FullCacheRestore(unittest.TestCase):
    def test_budget_and_complete_snapshot(self):
        pin, drive = fixture()
        with self.assertRaises(p.RestoreDenied):
            p.restore_cache(drive,(pin,),max_bytes=10,**args())
        with self.assertRaises(p.RestoreDenied):
            p.restore_cache(drive,(pin,pin),max_bytes=4000000,**args())
        self.assertEqual(drive.calls,[])
        result = p.restore_cache(drive,(pin,),max_bytes=2000000,**args())
        self.assertEqual(result.partitions[0].scope,pin.scope)
        self.assertEqual(result.bytes_restored,len(drive.raw)+len(drive.manifest_raw))
        self.assertEqual(p.restore_cache(drive,(),max_bytes=0,**args()).partitions,())
