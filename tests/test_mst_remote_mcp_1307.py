import unittest
from scripts.mst_remote_mcp_observed1244 import *
from test_mst_remote_mcp_1249 import token_policy
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1251 import callback, body

class CodeExchangeBindingTests(unittest.TestCase):
    def test_coherently_rewritten_code_and_exchange_rejected(self):
        a = observed_authorization(token_policy(), NOW)
        g = ObservedCodeGuard(a, NOW)
        p = g.begin(callback(a), NOW)
        object.__setattr__(p.callback, "code", "changed-code")
        object.__setattr__(p, "exchange", scoped_code_exchange(a.policy.policy, p.callback, NOW))
        with self.assertRaisesRegex(ObservedDenied, "OBSERVED_EXCHANGE_DENIED"):
            g.complete(p, body(), NOW)
        self.assertIsNone(g._exchange_pin)
        with self.assertRaises(ObservedDenied):
            g.complete(p, body(), NOW)
