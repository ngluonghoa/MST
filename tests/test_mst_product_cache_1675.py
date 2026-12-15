import unittest
from scripts import mst_product_cache1674 as p
from test_mst_product_cache_1674 import fixture
from test_mst_private_unpublished_manifest242 import PARENT, MANIFESTS

def args():
    return dict(chunks_id=PARENT, manifests_id=MANIFESTS, authorize=lambda scope: True,
                confirm="READ_UNPUBLISHED_CACHE_ONLY")

class ManifestDriveRead(unittest.TestCase):
    def test_two_reads_no_write(self):
        pin, drive = fixture()
        raw, ref = p.read_pinned_manifest(drive, pin, **args())
        self.assertEqual((raw, ref.sha256), (drive.manifest_raw, drive.digest))
        self.assertEqual(drive.manifest_media_reads, 2)
        self.assertTrue(all(call[0] == "GET" for call in drive.calls))

    def test_revocation_and_corruption(self):
        pin, drive = fixture()
        with self.assertRaises(p.RestoreDenied):
            p.read_pinned_manifest(drive, pin, **(args() | {"authorize": lambda _: False}))
        self.assertEqual(drive.calls, [])
        drive.manifest_tamper_second = True
        with self.assertRaises(ValueError):
            p.read_pinned_manifest(drive, pin, **args())
