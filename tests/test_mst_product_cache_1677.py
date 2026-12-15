import unittest
from scripts import mst_product_cache1674 as p
from test_mst_product_cache_1674 import fixture
from test_mst_product_cache_1675 import args

class ChunkDriveRead(unittest.TestCase):
    def test_two_reads_private_source(self):
        pin, drive = fixture()
        ref = p.restore_manifest_bytes(drive.manifest_raw, pin)
        self.assertEqual(p.read_pinned_chunk(drive, pin, ref, **args()), drive.raw)
        self.assertEqual(drive.media_reads, 2)
        self.assertTrue(all(call[0] == "GET" for call in drive.calls))

    def test_shared_or_version_changed(self):
        for flag in ("file_shared", "change_version"):
            pin, drive = fixture()
            setattr(drive, flag, True)
            ref = p.restore_manifest_bytes(drive.manifest_raw, pin)
            with self.assertRaises(ValueError):
                p.read_pinned_chunk(drive, pin, ref, **args())
