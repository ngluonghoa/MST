import unittest

from scripts.mst_remote_mcp_dnse1229 import prepare_dnse_authorization, DnseCodeGuard, QualificationDenied
from scripts.mst_remote_mcp_token1179 import scoped_code_exchange
from test_mst_remote_mcp_1235 import token_policy
from test_mst_remote_mcp_1236 import NOW
from test_mst_remote_mcp_1237 import callback, body


class DnseExchangePinTests(unittest.TestCase):
    def test_coherent_callback_code_and_exchange_mutation_denied(self):
        i = prepare_dnse_authorization(token_policy(), NOW)
        g = DnseCodeGuard(i, NOW)
        p = g.begin(callback(i), NOW)
        object.__setattr__(p.result, "code", "other-code")
        object.__setattr__(p, "exchange", scoped_code_exchange(i.policy, p.result, NOW))
        with self.assertRaises(QualificationDenied):
            g.complete(p, body(), NOW)
        self.assertIsNone(g._pending_pin)
        with self.assertRaises(QualificationDenied):
            g.begin(callback(i), NOW)
