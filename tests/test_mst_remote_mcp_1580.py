import unittest
from scripts.mst_remote_mcp_http1219 import HttpDenied, require_bound_session
from test_mst_remote_mcp_1224 import ready
from test_mst_remote_mcp_1184 import fixture_lease


class DetachedBoundStateTests(unittest.TestCase):
    def test_missing_state_fields_are_redacted(self):
        for field in ("ready", "last_id", "session"):
            state = ready(fixture_lease())
            self.assertIs(require_bound_session(state), state)
            object.__delattr__(state, field)
            with self.assertRaisesRegex(HttpDenied, "HTTP_SESSION_STATE_DENIED"):
                require_bound_session(state)
