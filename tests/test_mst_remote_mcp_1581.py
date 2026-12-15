import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_http1219 import HttpDenied, prepare_initialize, accept_initialize
from test_mst_remote_mcp_1224 import init_reply
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1173 import NOW


class DetachedInitializeIntentTests(unittest.TestCase):
    def test_missing_fields_before_bearer_or_response_work(self):
        for field in ("request_id", "request", "lease"):
            pending = prepare_initialize(fixture_lease(), 1, NOW)
            self.assertEqual(accept_initialize(pending, init_reply(), NOW).last_id, 1)
            object.__delattr__(pending, field)
            with patch("scripts.mst_remote_mcp_http1219.prepare_initialize") as prepare, patch("scripts.mst_remote_mcp_http1219.rpc_response") as response:
                with self.assertRaisesRegex(HttpDenied, "HTTP_INITIALIZE_BINDING_DENIED"):
                    accept_initialize(pending, init_reply(), NOW)
                prepare.assert_not_called()
                response.assert_not_called()
