import unittest

from scripts.mst_remote_mcp_evidence1239 import select_metadata, EvidenceDenied
from scripts.mst_remote_mcp_discovery1159 import discovery_provider


class SelectedMetadataOwnershipTests(unittest.TestCase):
    def test_reader_owned_nested_metadata_is_detached(self):
        p = discovery_provider("DNSE")
        raw = {"authorization_servers": ["https://mcp.dnse.com.vn"]}
        selected = select_metadata(("fixture",), p, lambda u, p: raw)
        raw["authorization_servers"].append("https://example.invalid")
        self.assertEqual(selected.metadata, {"authorization_servers": ["https://mcp.dnse.com.vn"]})

    def test_non_json_reader_payload_is_denied(self):
        with self.assertRaises(EvidenceDenied):
            select_metadata(("fixture",), discovery_provider("DNSE"), lambda u, p: {"invalid": object()})
