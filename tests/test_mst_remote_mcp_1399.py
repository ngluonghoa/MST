import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_evidence1239 import SelectedMetadata, EvidenceDenied, public_projection, selected_public_metadata
from test_mst_remote_mcp_1239 import reader

class DirectMetadataProjectionTests(unittest.TestCase):
    def test_exact_selected_record_and_source_url(self):
        class UrlAlias(str):
            pass
        class SelectedAlias(SelectedMetadata):
            pass
        r, a = selected_public_metadata("DNSE", reader)
        self.assertEqual(public_projection("DNSE", r, a)["resource_url"], r.url)
        for bad in (None, SelectedAlias(r.url, r.metadata), replace(r, url=UrlAlias(r.url))):
            with self.assertRaisesRegex(EvidenceDenied, "METADATA_SOURCE_DENIED"):
                public_projection("DNSE", bad, a)
