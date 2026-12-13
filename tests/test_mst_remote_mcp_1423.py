import unittest
from scripts.mst_remote_mcp_discovery1159 import require_utf8_media_type, DiscoveryError

class DirectMediaPolicyTests(unittest.TestCase):
    def test_no_coercive_allowlist_membership(self):
        class Alias(tuple):
            pass
        class Text(str):
            pass
        for allowed in ("application/json", ["application/json"], Alias(("application/json",)), (Text("application/json"),)):
            with self.assertRaisesRegex(DiscoveryError, "MEDIA_TYPE_DENIED"):
                require_utf8_media_type("application/json", allowed)
        self.assertEqual(require_utf8_media_type("application/json; charset=utf-8", ("application/json",)), "application/json")
