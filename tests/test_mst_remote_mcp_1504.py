import unittest
from scripts.mst_remote_mcp_evidence1239 import EvidenceDenied, select_metadata, selected_public_metadata
from test_mst_remote_mcp_1239 import reader

class PublicMetadataReaderTests(unittest.TestCase):
    def test_noncallable_reader_denied_before_access(self):
        with self.assertRaisesRegex(EvidenceDenied, "METADATA_READER_DENIED"):
            select_metadata(("https://example.invalid",), None, None)
        self.assertEqual(len(selected_public_metadata("DNSE", reader)), 2)
