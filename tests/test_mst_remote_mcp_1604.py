import unittest
from scripts.mst_remote_mcp_discovery1159 import (
    DiscoveryError, _first_metadata, remote_provider, resource_metadata_urls,
)


class DiscoveryReaderBoundaryTests(unittest.TestCase):
    def test_injected_reader_is_bounded_and_detached(self):
        provider = remote_provider("SSI")
        urls = resource_metadata_urls(provider)
        original = {"nested": [{"value": "ok"}]}
        result = _first_metadata(urls, provider, lambda *_: original)
        original["nested"][0]["value"] = "changed"
        self.assertEqual(result, {"nested": [{"value": "ok"}]})
        for bad in ({"x": {1: "bad"}}, {"x": "é" * 12000}, {"x": float("inf")}):
            with self.assertRaises(DiscoveryError):
                _first_metadata(urls, provider, lambda *_: bad)
        with self.assertRaises(DiscoveryError):
            _first_metadata(urls, provider, None)
