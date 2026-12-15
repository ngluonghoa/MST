import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_http1219 import HttpDenied, ToolInventory, prepare_list, accept_list
from test_mst_remote_mcp_1224 import ready, listing
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1173 import NOW


class DetachedListIntentTests(unittest.TestCase):
    def test_missing_fields_before_bearer_or_response_work(self):
        for field in ("request_id", "request", "bound", "inventory"):
            pending = prepare_list(ready(fixture_lease()), ToolInventory(), 2, NOW)
            self.assertTrue(accept_list(pending, listing(), NOW)[1].complete)
            object.__delattr__(pending, field)
            with patch("scripts.mst_remote_mcp_http1219.prepare_list") as prepare, patch("scripts.mst_remote_mcp_http1219.rpc_response") as response:
                with self.assertRaisesRegex(HttpDenied, "HTTP_LIST_BINDING_DENIED"):
                    accept_list(pending, listing(), NOW)
                prepare.assert_not_called()
                response.assert_not_called()
