from dataclasses import replace
import unittest
from scripts import mst_product_cache1674 as p
from test_mst_product_cache_1674 import fixture
from test_mst_product_cache_1675 import args

class PairedRestore(unittest.TestCase):
    def test_immutable_quarantine(self):
        pin, drive = fixture()
        value = p.restore_partition(drive, pin, **args())
        self.assertEqual(value.chunk_bytes, drive.raw)
        self.assertFalse(value.signal_eligible)
        self.assertFalse(value.cache_head_published)
        self.assertTrue(all(call[0] == "GET" for call in drive.calls))
        with self.assertRaises(p.RestoreDenied):
            replace(value, chunk_bytes=b"corrupt")

    def test_late_authorization_failure(self):
        pin, drive = fixture()
        grants = iter([True, True, False])
        with self.assertRaises(p.RestoreDenied):
            p.restore_partition(drive, pin, **(args() | {"authorize": lambda _: next(grants)}))
