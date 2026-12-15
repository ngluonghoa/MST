import unittest
from scripts.mst_remote_mcp_binding1294 import BindingDenied
from scripts.mst_remote_mcp_http1219 import BoundSession
from scripts.mst_remote_mcp_runtime1189 import LegacyCapabilities, LegacySession
from scripts.mst_remote_mcp_session1254 import ObservedRuntime
class BoundSnapshotTests(unittest.TestCase):
    def test_omitted_default_identity(self):
        caps = LegacyCapabilities("2025-11-25", True, False)
        for field in ("ready", "session_id"):
            session = LegacySession(caps)
            bound = BoundSession(None, session, 1)
            self.assertIs(ObservedRuntime._snapshot_bound(bound)[-1], False)
            object.__delattr__(bound if field == "ready" else session, field)
            with self.assertRaisesRegex(BindingDenied, "BINDING_SESSION_DENIED"):
                ObservedRuntime._snapshot_bound(bound)
