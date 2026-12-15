import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_observed1244 import require_qualified, ObservedDenied
from test_mst_remote_mcp_1246 import qualified

class IncompleteObservedMetadataTests(unittest.TestCase):
    def test_missing_fields_denied_before_provider(self):
        for field in ("observed", "resource", "authorization"):
            q = qualified()
            object.__delattr__(q, field)
            with patch("scripts.mst_remote_mcp_observed1244.require_provider", side_effect=AssertionError("late denial")):
                with self.assertRaisesRegex(ObservedDenied, "OBSERVED_QUALIFICATION_DENIED"):
                    require_qualified(q)
