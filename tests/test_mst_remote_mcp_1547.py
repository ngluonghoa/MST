import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_discovery1159 import DiscoveryError, require_utf8_media_type

class MediaAllowlistPreflightTests(unittest.TestCase):
    def test_length_precedes_regex(self):
        self.assertEqual(require_utf8_media_type("application/json", ("application/json",)), "application/json")
        with patch("scripts.mst_remote_mcp_discovery1159.re.fullmatch") as match:
            with self.assertRaisesRegex(DiscoveryError, "MEDIA_TYPE_DENIED"):
                require_utf8_media_type("application/json", ("a"*129, ))
            match.assert_not_called()
