from dataclasses import replace
import json
import unittest
from scripts import mst_product_cache1674 as p
from test_mst_product_cache_1674 import fixture
from test_mst_product_cache_1675 import args

class PrivateCacheConsumer(unittest.TestCase):
    def test_exact_scope_and_redacted_inventory(self):
        pin, drive = fixture()
        cache = p.restore_cache(drive,(pin,),max_bytes=2000000,**args())
        kw = {"authorize":lambda _:True,"confirm":"READ_UNPUBLISHED_CACHE_ONLY"}
        raw = p.read_restored_native(cache,pin,**kw)
        raw["FICTIONAL_ONLY"].append(4)
        self.assertEqual(p.read_restored_native(cache,pin,**kw),{"FICTIONAL_ONLY":[1,2,3]})
        with self.assertRaises(p.RestoreDenied):
            p.read_restored_native(cache,replace(pin,provider="SSI"),**kw)
        with self.assertRaises(p.RestoreDenied):
            p.read_restored_native(cache,pin,**(kw|{"authorize":lambda _:False}))
        report=p.private_cache_inventory(cache)
        self.assertFalse(report["signal_eligible"])
        self.assertNotIn(pin.sha256,json.dumps(report))
        self.assertNotIn("FICTIONAL_ONLY",json.dumps(report))

    def test_invalid_chunk_reference_before_http(self):
        pin, drive = fixture()
        ref = p.restore_manifest_bytes(drive.manifest_raw, pin)
        with self.assertRaises(p.RestoreDenied):
            replace(ref, sha256="' or trashed = true")
        self.assertEqual(drive.calls, [])
