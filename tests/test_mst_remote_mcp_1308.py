import unittest
from datetime import timedelta
from scripts.mst_remote_mcp_observed1244 import *
from test_mst_remote_mcp_1249 import token_policy
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1251 import callback, body

class CodeClockBindingTests(unittest.TestCase):
    def test_rollback_inside_valid_window_holds_exchange(self):
        a = observed_authorization(token_policy(), NOW)
        g = ObservedCodeGuard(a, NOW)
        p = g.begin(callback(a), NOW + timedelta(seconds=2))
        with self.assertRaises(ObservedDenied):
            g.complete(p, body(), NOW + timedelta(seconds=1))
        with self.assertRaises(ObservedDenied):
            g.complete(p, body(), NOW + timedelta(seconds=3))
