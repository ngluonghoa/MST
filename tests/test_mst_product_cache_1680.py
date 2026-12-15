from dataclasses import replace
import unittest
from scripts import mst_product_cache1674 as p
from test_mst_product_cache_1674 import fixture
from test_mst_product_cache_1675 import args

class IncrementalRestorePlan(unittest.TestCase):
    def test_refresh_unchanged_and_remove(self):
        pin, drive = fixture()
        old = p.restore_cache(drive,(pin,),max_bytes=2000000,**args())
        new = replace(pin,source_run=str(int(pin.source_run)+1),sha256="a"*64)
        self.assertEqual(p.plan_restore_delta(old,(pin,)).unchanged,(pin,))
        self.assertEqual(p.plan_restore_delta(old,(new,)).refresh,(new,))
        self.assertEqual(p.plan_restore_delta(old,()).removed,(pin.scope,))
        with self.assertRaises(p.RestoreDenied):
            p.plan_restore_delta(old,(replace(pin,sha256="b"*64),))
