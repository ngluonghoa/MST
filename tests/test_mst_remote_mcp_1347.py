import unittest

from scripts.mst_remote_mcp_dnse1229 import prepare_dnse_authorization, DnseCodeGuard, QualificationDenied
from scripts.mst_remote_mcp_token1179 import scoped_authorization_url
from test_mst_remote_mcp_1235 import token_policy
from test_mst_remote_mcp_1236 import NOW
from test_mst_remote_mcp_1237 import callback


class DnseCodeAuthorizationPinTests(unittest.TestCase):
    def test_coherent_scope_and_url_rewrite_denied(self):
        i = prepare_dnse_authorization(token_policy(), NOW)
        g = DnseCodeGuard(i, NOW)
        object.__setattr__(i.policy, "requested_scopes", "other.read")
        object.__setattr__(i, "url", scoped_authorization_url(i.policy, i.session, NOW))
        with self.assertRaises(QualificationDenied):
            g.begin(callback(i), NOW)
        self.assertIsNone(g._authorization_pin)
