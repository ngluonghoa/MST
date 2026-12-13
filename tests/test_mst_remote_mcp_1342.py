import unittest

from scripts.mst_remote_mcp_http1219 import HttpDenied, require_bound_session
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1224 import bound


class BoundSessionLeaseTests(unittest.TestCase):
    def test_mutated_lease_denied_by_bound_session_validator(self):
        session = bound(fixture_lease())
        object.__setattr__(session.lease.secrets, "access_token", "bad\n")
        with self.assertRaises(HttpDenied):
            require_bound_session(session)

    def test_valid_bound_session_preserved(self):
        session = bound(fixture_lease())
        self.assertIs(require_bound_session(session), session)
