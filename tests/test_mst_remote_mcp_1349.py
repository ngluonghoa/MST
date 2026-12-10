import unittest
from datetime import timedelta

from scripts.mst_remote_mcp_dnse1229 import prepare_dnse_authorization, DnseCodeGuard, QualificationDenied
from test_mst_remote_mcp_1235 import token_policy
from test_mst_remote_mcp_1236 import NOW
from test_mst_remote_mcp_1237 import callback, body


class DnseCodeClockTests(unittest.TestCase):
    def test_completion_before_callback_time_denied(self):
        i = prepare_dnse_authorization(token_policy(), NOW)
        g = DnseCodeGuard(i, NOW)
        p = g.begin(callback(i), NOW + timedelta(seconds=2))
        with self.assertRaises(QualificationDenied):
            g.complete(p, body(), NOW + timedelta(seconds=1))
        self.assertIsNone(g._pending)
        with self.assertRaises(QualificationDenied):
            g.begin(callback(i), NOW + timedelta(seconds=3))
