from dataclasses import replace
import unittest
from scripts import mst_product_cache1674 as p
from test_mst_product_cache_1674 import fixture
from test_mst_product_cache_1675 import args

class RecoveryReference(unittest.TestCase):
    def test_historical_recovery_not_current(self):
        pin, drive = fixture()
        current = replace(pin,source_run=str(int(pin.source_run)+1),sha256="a"*64)
        with self.assertRaises(p.RestoreDenied):
            p.recover_reference(drive,pin,current,**args())
        self.assertEqual(drive.calls,[])
        result = p.recover_reference(drive,current,pin,**args())
        self.assertFalse(result.usable_as_current_head)
        self.assertEqual(result.historical.chunk_bytes,drive.raw)
