import unittest

from scripts.mst_remote_mcp_discovery1159 import DiscoveryError, decode_metadata


class MetadataUnicodeScalarTests(unittest.TestCase):
    def test_lone_surrogates_denied_in_keys_and_values(self):
        for raw in (b'{"key":"\\ud800"}', b'{"\\udfff":1}', b'{"a":[{"b":"\\ud800"}]}'):
            with self.assertRaises(DiscoveryError):
                decode_metadata(raw)

    def test_valid_surrogate_pair_remains_valid(self):
        self.assertEqual(decode_metadata(b'{"key":"\\ud83d\\ude00"}'), {"key": "\U0001f600"})
