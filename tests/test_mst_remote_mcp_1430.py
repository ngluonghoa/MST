import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_evidence1239 import select_metadata, EvidenceDenied
from scripts.mst_remote_mcp_discovery1159 import remote_provider, resource_metadata_urls

class DirectMetadataSourceTests(unittest.TestCase):
    def test_no_reader_before_all_candidates_qualified(self):
        p = remote_provider("DNSE")
        urls = resource_metadata_urls(p)
        seen = []
        def reader(url, provider):
            seen.append(url)
            return {}
        for candidates, provider in (((urls[0], "https://example.test/"), p),
                                     (urls, replace(p, host="example.test")), (urls, None)):
            with self.assertRaisesRegex(EvidenceDenied, "METADATA_SOURCE_DENIED"):
                select_metadata(candidates, provider, reader)
        self.assertEqual(seen, [])
        self.assertEqual(select_metadata(urls, p, reader).url, urls[0])
