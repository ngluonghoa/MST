import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_discovery1159 import DiscoveryError, _advertised

class AdvertisedCardinalityPreflightTests(unittest.TestCase):
    def test_cardinality_precedes_regex(self):
        items = [str(i) for i in range(100)]
        self.assertTrue(_advertised({"x":items}, "x", "99"))
        with patch("scripts.mst_remote_mcp_discovery1159.re.fullmatch") as match:
            with self.assertRaisesRegex(DiscoveryError, "AUTHORIZATION_CAPABILITY_INVALID"):
                _advertised({"x":items+["100"]}, "x", "99")
            match.assert_not_called()
