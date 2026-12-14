import unittest
from scripts.mst_remote_mcp_evidence1239 import EvidenceDenied, public_projection, selected_public_metadata
from test_mst_remote_mcp_1239 import reader


class IncompleteMetadataSelectionTests(unittest.TestCase):
    def test_missing_selected_fields(self):
        for side in (0,1):
            for field in ("url","metadata"):
                pair = selected_public_metadata("DNSE",reader)
                self.assertEqual(public_projection("DNSE",*pair)["provider"],"DNSE")
                object.__delattr__(pair[side],field)
                with self.assertRaisesRegex(EvidenceDenied,"METADATA_SOURCE_DENIED"):
                    public_projection("DNSE",*pair)
