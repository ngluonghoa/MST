import unittest
from dataclasses import replace
from unittest.mock import patch
from scripts.mst_remote_mcp_evidence1239 import EvidenceDenied, public_projection, selected_public_metadata
from test_mst_remote_mcp_1239 import reader


class SelectedProjectionURLBudgetTests(unittest.TestCase):
    def test_invalid_urls_denied_before_canonical_payload(self):
        resource, auth = selected_public_metadata("DNSE", reader)
        self.assertEqual(public_projection("DNSE", resource, auth)["provider"], "DNSE")
        with patch("scripts.mst_remote_mcp_evidence1239.canonical_bytes") as canonical:
            for r, a in ((replace(resource, url="x" * 2049), auth), (resource, replace(auth, url=""))):
                with self.assertRaisesRegex(EvidenceDenied, "METADATA_SOURCE_DENIED"):
                    public_projection("DNSE", r, a)
            canonical.assert_not_called()
