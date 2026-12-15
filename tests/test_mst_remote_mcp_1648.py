import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_observed1244 import require_token_policy, ObservedDenied
from test_mst_remote_mcp_1249 import token_policy

class IncompleteObservedPolicyTests(unittest.TestCase):
    def test_missing_fields_denied_early(self):
        for field in ("registered", "policy"):
            p = token_policy()
            object.__delattr__(p, field)
            with patch("scripts.mst_remote_mcp_observed1244.require_standalone_token_policy", side_effect=AssertionError("late denial")):
                with self.assertRaisesRegex(ObservedDenied, "OBSERVED_TOKEN_POLICY_DENIED"):
                    require_token_policy(p)
