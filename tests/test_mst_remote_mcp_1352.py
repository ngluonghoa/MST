import unittest

from scripts.mst_remote_mcp_evidence1239 import select_metadata, EvidenceDenied
from scripts.mst_remote_mcp_discovery1159 import discovery_provider, resource_metadata_urls


class SelectedMetadataOwnershipTests(unittest.TestCase):
    def test_reader_owned_nested_metadata_is_detached(self):
        p = discovery_provider("DNSE")
        raw = {"authorization_servers": ["https://mcp.dnse.com.vn"]}
        selected = select_metadata(resource_metadata_urls(p), p, lambda u, p: raw)
        raw["authorization_servers"].append("https://example.invalid")
        self.assertEqual(selected.metadata, {"authorization_servers": ["https://mcp.dnse.com.vn"]})

    def test_non_json_reader_payload_is_denied(self):
        p = discovery_provider("DNSE")
        with self.assertRaises(EvidenceDenied) as caught:
            select_metadata(resource_metadata_urls(p), p, lambda u, p: {"invalid": object()})
        self.assertNotEqual(str(caught.exception), "METADATA_SOURCE_DENIED")
