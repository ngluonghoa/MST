import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_observed1244 import observed_authorization, require_authorization, ObservedDenied
from test_mst_remote_mcp_1249 import token_policy
from test_mst_remote_mcp_1250 import NOW

class IncompleteObservedAuthorizationTests(unittest.TestCase):
    def test_missing_fields_denied_early(self):
        for field in ("policy", "session", "url"):
            a = observed_authorization(token_policy(), NOW)
            object.__delattr__(a, field)
            with patch("scripts.mst_remote_mcp_observed1244.require_token_policy", side_effect=AssertionError("late denial")):
                with self.assertRaisesRegex(ObservedDenied, "OBSERVED_AUTHORIZATION_DENIED"):
                    require_authorization(a, NOW)
