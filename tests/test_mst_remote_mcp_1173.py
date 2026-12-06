import unittest

from datetime import datetime, timedelta, timezone
from scripts.mst_remote_mcp_oauth1169 import OAuthDenied, new_session, require_live_session
from test_mst_remote_mcp_1170 import fixture_client

NOW=datetime(2026,12,6,tzinfo=timezone.utc)

class SessionTests(unittest.TestCase):
    def test_lifetime_and_redaction(self):
        s=new_session(fixture_client(),NOW)
        self.assertNotIn(s.state,repr(s))
        self.assertNotIn(s.verifier,repr(s))
        require_live_session(s,NOW)
        for t in (NOW-timedelta(seconds=1),s.expires_at):
            with self.assertRaises(OAuthDenied):
                require_live_session(s,t)
    def test_invalid_ttl_and_clock(self):
        for ttl in (True,0,601):
            with self.assertRaises(OAuthDenied):
                new_session(fixture_client(),NOW,ttl)
        with self.assertRaises(OAuthDenied):
            new_session(fixture_client(),NOW.replace(tzinfo=None))

