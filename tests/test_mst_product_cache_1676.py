from dataclasses import replace
from hashlib import sha256
import json
import unittest
from scripts import mst_product_cache1674 as p
from test_mst_product_cache_1674 import fixture

class RestoreChunk(unittest.TestCase):
    def test_original_source_and_wrong_scope(self):
        pin, drive = fixture()
        ref = p.restore_manifest_bytes(drive.manifest_raw, pin)
        self.assertEqual(p.restore_chunk_bytes(drive.raw, ref)["raw_native"], {"FICTIONAL_ONLY":[1,2,3]})
        with self.assertRaises(p.RestoreDenied):
            p.restore_chunk_bytes(drive.raw, replace(ref, provider="SSI"))

    def test_resealed_promotion_denied(self):
        pin, drive = fixture()
        ref = p.restore_manifest_bytes(drive.manifest_raw, pin)
        v = json.loads(drive.raw)
        v["eligible_for_signals"] = True
        raw = json.dumps(v).encode()
        with self.assertRaises(p.RestoreDenied):
            p.restore_chunk_bytes(raw, replace(ref, sha256=sha256(raw).hexdigest(), bytes_verified=len(raw)))
