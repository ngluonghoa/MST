import unittest
from dataclasses import replace

from scripts.mst_remote_mcp_http1219 import HttpDenied, require_bound_session
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1224 import bound


class BoundProtocolIdentityTests(unittest.TestCase):
    def test_other_legacy_version_cannot_replace_selected_protocol(self):
        session = bound(fixture_lease())
        for version in ("2025-03-26", "2025-06-18"):
            changed = replace(session, session=replace(session.session,
                              capabilities=replace(session.session.capabilities, version=version)))
            with self.assertRaises(HttpDenied):
                require_bound_session(changed)
        self.assertIs(require_bound_session(session), session)
