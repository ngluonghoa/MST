import unittest
from dataclasses import replace
from datetime import datetime, timezone, timedelta
from urllib.parse import urlsplit,parse_qs
from scripts.mst_remote_mcp_observed1244 import *
from test_mst_remote_mcp_1249 import token_policy

NOW=datetime(2026,12,8,tzinfo=timezone.utc)
class ObservedAuthorizationTests(unittest.TestCase):
    def test_provider_bound_authorization_and_expiry(self):
        a=observed_authorization(token_policy(),NOW,ttl_seconds=30)
        self.assertEqual(urlsplit(a.url).path,"/api/oauth/authorize")
        self.assertEqual(parse_qs(urlsplit(a.url).query)["resource"],["https://ai.vcbs.com.vn/api/mcp"])
        self.assertNotIn(a.session.state,repr(a))
        require_authorization(a,NOW)
        with self.assertRaises(ValueError):
            require_authorization(a,NOW+timedelta(seconds=30))
        with self.assertRaises(ObservedDenied):
            require_authorization(replace(a,url=a.url+"&scope=other"),NOW)
