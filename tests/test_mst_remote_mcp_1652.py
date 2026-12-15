import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_observed1244 import observed_provider, require_provider, ObservedDenied
from test_mst_remote_mcp_1244 import bundle

class IncompleteObservedProviderTests(unittest.TestCase):
    def test_missing_fields_before_reconstruction(self):
        for field in ("bundle", "provider", "resource_url", "authorization_url", "endpoints", "capabilities", "projection_sha256"):
            observed = observed_provider(bundle(), "DNSE")
            object.__delattr__(observed, field)
            with patch("scripts.mst_remote_mcp_observed1244.observed_provider", side_effect=AssertionError("late denial")):
                with self.assertRaisesRegex(ObservedDenied, "OBSERVED_PROVIDER_DENIED"):
                    require_provider(observed)
