import unittest
from scripts.mst_remote_mcp_observed1244 import *
from test_mst_remote_mcp_1249 import token_policy
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1251 import callback, body

class CodeTerminalDisposalTests(unittest.TestCase):
    def test_success_invalid_grant_and_abandon_drop_owned_references(self):
        for action in ("success", "bad", "abandon"):
            a = observed_authorization(token_policy(), NOW)
            g = ObservedCodeGuard(a, NOW)
            p = g.begin(callback(a), NOW)
            if action == "success":
                self.assertEqual(g.complete(p, body(), NOW).lease.generation, 0)
            elif action == "bad":
                with self.assertRaises(ValueError):
                    g.complete(p, b"{}", NOW)
            else:
                g.abandon_ambiguous(p)
            for name in ("_a", "_consumer", "_authorization_pin", "_exchange_pin", "_pending", "_last_now"):
                self.assertIsNone(getattr(g, name))
            with self.assertRaises(ObservedDenied):
                g.begin(callback(a), NOW)
