import unittest

from scripts.mst_remote_mcp_http1219 import HttpDenied, ResponseEnvelope, response_header


class ExactHeaderSelectorTests(unittest.TestCase):
    def test_nonexact_selector_cannot_override_header_lookup(self):
        class HeaderAlias(str):
            def lower(self):
                return "content-type"

        reply = ResponseEnvelope(200, (("Content-Type", "application/json"),), b"")
        for name in (HeaderAlias("Different"), None, "bad name", ""):
            with self.assertRaisesRegex(HttpDenied, "HTTP_HEADER_NAME_DENIED"):
                response_header(reply, name)
        self.assertEqual(response_header(reply, "CONTENT-TYPE"), "application/json")
