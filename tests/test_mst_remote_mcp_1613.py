import unittest
from scripts.mst_remote_mcp_discovery1159 import remote_provider, resource_metadata_urls
from scripts.mst_remote_mcp_evidence1239 import EvidenceDenied, select_metadata


class EvidenceReaderJsonDomainTests(unittest.TestCase):
    def test_selected_metadata_does_not_coerce_tuple_extensions(self):
        p = remote_provider("SSI")
        urls = resource_metadata_urls(p)
        self.assertEqual(select_metadata(urls, p, lambda *_: {"x": [1]}).metadata, {"x": [1]})
        with self.assertRaisesRegex(EvidenceDenied, "METADATA_OBJECT_REQUIRED"):
            select_metadata(urls, p, lambda *_: {"x": (1,)})
