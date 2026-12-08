import unittest
from datetime import datetime, timezone, timedelta
from dataclasses import replace
from urllib.parse import parse_qs,urlsplit
from scripts.mst_remote_mcp_dnse1229 import *
from test_mst_remote_mcp_1235 import token_policy
NOW=datetime(2026,12,8,tzinfo=timezone.utc)
class AuthorizationBindingTests(unittest.TestCase):
    def test_scope_and_expiry(self):
        i=prepare_dnse_authorization(token_policy(),NOW,ttl_seconds=30)
        q=parse_qs(urlsplit(i.url).query)
        self.assertEqual(q["scope"],["fictional.read"])
        self.assertEqual(q["resource"],["https://mcp.dnse.com.vn/mcp"])
        self.assertNotIn(i.session.state,repr(i))
        require_authorization_intent(i,NOW)
        with self.assertRaises(ValueError):
            require_authorization_intent(i,NOW+timedelta(seconds=30))
        with self.assertRaises(QualificationDenied):
            require_authorization_intent(replace(i,url=i.url+"&scope=other"),NOW)
