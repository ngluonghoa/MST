import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_observed1244 import require_client, ObservedDenied
from test_mst_remote_mcp_1248 import registered

class IncompleteObservedClientTests(unittest.TestCase):
    def test_missing_fields_fixed_denial(self):
        for field in ("qualification", "intent", "client"):
            c = registered()
            object.__delattr__(c, field)
            with patch("scripts.mst_remote_mcp_observed1244.require_qualified", side_effect=AssertionError("late denial")):
                with self.assertRaisesRegex(ObservedDenied, "OBSERVED_CLIENT_DENIED"):
                    require_client(c)
