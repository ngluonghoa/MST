import unittest

from scripts.mst_remote_mcp_discovery1159 import decode_metadata, DiscoveryError


class MetadataWireTypeTests(unittest.TestCase):
    def test_bytes_subclass_cannot_override_wire_decoding(self):
        class Forged(bytes):
            def decode(self, *args, **kwargs):
                return '{"fixture":1}'

        with self.assertRaises(DiscoveryError):
            decode_metadata(Forged(b"invalid"))
        self.assertEqual(decode_metadata(b'{"fixture":1}'), {"fixture": 1})
