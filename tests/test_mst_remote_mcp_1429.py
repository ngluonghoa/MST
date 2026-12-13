import unittest
from scripts.mst_remote_mcp_evidence1239 import select_metadata, EvidenceDenied
from scripts.mst_remote_mcp_discovery1159 import remote_provider, resource_metadata_urls

class DirectMetadataCandidatesTests(unittest.TestCase):
    def test_exact_candidate_list_before_reader(self):
        class Text(str):
            pass
        p = remote_provider("DNSE")
        urls = resource_metadata_urls(p)
        seen = []
        def reader(url, provider):
            seen.append(url)
            return {"fixture": True}
        for value in (list(urls), (), (urls[0], urls[0]), (Text(urls[0]),), urls * 2):
            with self.assertRaisesRegex(EvidenceDenied, "METADATA_CANDIDATES_DENIED"):
                select_metadata(value, p, reader)
        self.assertEqual(seen, [])
        self.assertEqual(select_metadata(urls, p, reader).url, urls[0])
