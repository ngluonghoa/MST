from dataclasses import replace
from hashlib import sha256
import json
import unittest
from scripts import mst_product_cache1674 as p
from test_mst_private_unpublished_manifest242 import stage, MANIFEST_FILE, FILE, RUN

def fixture():
    receipt, drive = stage()
    pin = p.ManifestPin(MANIFEST_FILE, receipt.manifest_sha256, "DNSE", "FPT", "D1", RUN)
    drive.calls.clear()
    drive.manifest_media_reads = drive.manifest_metadata_reads = 0
    drive.media_reads = drive.metadata_reads = 0
    return pin, drive

class RestoreManifest(unittest.TestCase):
    def test_pinned_manifest_resolves_chunk(self):
        pin, drive = fixture()
        ref = p.restore_manifest_bytes(drive.manifest_raw, pin)
        self.assertEqual((ref.file_id, ref.sha256, ref.bytes_verified), (FILE, drive.digest, len(drive.raw)))

    def test_pin_and_authority_denials(self):
        pin, drive = fixture()
        with self.assertRaises(p.RestoreDenied):
            p.restore_manifest_bytes(drive.manifest_raw, replace(pin, symbol="HPG"))
        altered = json.loads(drive.manifest_raw)
        altered["trading_eligible"] = True
        raw = json.dumps(altered, sort_keys=True, separators=(",", ":")).encode()
        with self.assertRaises(p.RestoreDenied):
            p.restore_manifest_bytes(raw, replace(pin, sha256=sha256(raw).hexdigest()))
