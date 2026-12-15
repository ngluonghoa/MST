import unittest
from scripts import mst_product_cache1674 as p
from test_mst_product_cache_1674 import fixture
from test_mst_product_cache_1675 import args

class IncrementalExecution(unittest.TestCase):
    def test_unchanged_media_reuse_and_full_parity(self):
        pin, drive = fixture()
        prior = p.restore_cache(drive,(pin,),max_bytes=2000000,**args())
        before = (drive.media_reads, drive.manifest_media_reads)
        result = p.restore_incremental(drive,prior,(pin,),max_bytes=2000000,**args())
        self.assertEqual(result,prior)
        self.assertEqual((drive.media_reads,drive.manifest_media_reads),before)
        self.assertEqual(p.restore_incremental(drive,prior,(),max_bytes=0,**args()).partitions,())
        with self.assertRaises(p.RestoreDenied):
            p.restore_incremental(drive,prior,(pin,),max_bytes=2000000,**(args()|{"authorize":lambda _:False}))

    def test_changed_version_reloads_pinned_bytes(self):
        pin, drive = fixture()
        prior = p.restore_cache(drive,(pin,),max_bytes=2000000,**args())
        drive.change_version = True
        result = p.restore_incremental(drive,prior,(pin,),max_bytes=2000000,**args())
        self.assertEqual(result.partitions[0].chunk_version,"2")
        self.assertEqual(result.partitions[0].chunk_bytes,prior.partitions[0].chunk_bytes)
