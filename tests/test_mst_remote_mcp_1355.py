import unittest
from dataclasses import replace

from scripts.mst_remote_mcp_observed1244 import observed_provider, require_provider, ObservedDenied
from test_mst_remote_mcp_1244 import bundle


class ObservedProviderTypedPinTests(unittest.TestCase):
    def test_equal_integer_capability_is_not_boolean_evidence(self):
        o = observed_provider(bundle(), "DNSE")
        changed = replace(o, capabilities=replace(o.capabilities, refresh_token=1))
        with self.assertRaises(ObservedDenied):
            require_provider(changed)
        self.assertIs(require_provider(o), o)
