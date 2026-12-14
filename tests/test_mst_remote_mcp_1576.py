import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_evidence1239 import EvidenceDenied, select_metadata
from scripts.mst_remote_mcp_discovery1159 import discovery_provider, resource_metadata_urls
from test_mst_remote_mcp_1239 import reader


class SelectedCandidateLengthTests(unittest.TestCase):
    def test_deny_before_url_policy_and_reader(self):
        provider = discovery_provider("DNSE")
        self.assertTrue(select_metadata(resource_metadata_urls(provider), provider, reader).url)
        with patch("scripts.mst_remote_mcp_evidence1239.require_provider_url") as policy:
            with self.assertRaisesRegex(EvidenceDenied, "METADATA_CANDIDATES_DENIED"):
                select_metadata(("https://" + "x" * 2049,), provider, reader)
            policy.assert_not_called()
