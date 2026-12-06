import unittest

from scripts.mst_remote_mcp_discovery1159 import DiscoveryError, decode_metadata

class MetadataDecodeTests(unittest.TestCase):
    def test_object(self):
        self.assertEqual(decode_metadata(b'{"a":1}'), {"a": 1})

    def test_denials(self):
        for body in (b"", b"[" + b" " * 65536, b"[]", b'{"a":1,"a":2}',
                     b'{"a":NaN}', b'\xff', b'{'):
            with self.subTest(body=body[:20]), self.assertRaises(DiscoveryError):
                decode_metadata(body)

