import unittest
from unittest.mock import patch

from scripts.mst_remote_mcp_discovery1159 import (DiscoveryError, remote_provider,
    fetch_metadata, require_utf8_media_type)
from scripts.mst_remote_mcp_http1219 import ResponseEnvelope, HttpDenied, response_media
from scripts.mst_remote_mcp_dcr1199 import RegistrationDenied, registration_response


class Utf8MediaBoundaryTests(unittest.TestCase):
    def test_ambiguous_and_unsupported_parameters_denied(self):
        for bad in ("application/json; charset=latin1", "application/json; charset=utf-8; charset=utf-8",
                    "application/json; profile=other", "application/json;", "application/json\n"):
            with self.subTest(media=bad), self.assertRaises(DiscoveryError):
                require_utf8_media_type(bad, ("application/json",))
            with self.assertRaises(RegistrationDenied):
                registration_response(201, bad, b'{}')
        for bad in ("text/event-stream; charset=latin1", "application/json; charset=utf-8; charset=latin1"):
            with self.assertRaises(HttpDenied):
                response_media(ResponseEnvelope(200, (("Content-Type", bad),), b'{}'))
        for good in ("application/json", "Application/JSON; Charset=UTF-8",
                     'application/json; charset="utf-8"'):
            self.assertEqual(require_utf8_media_type(good, ("application/json",)), "application/json")
            self.assertEqual(registration_response(201, good, b'{}'), {})
        self.assertEqual(response_media(ResponseEnvelope(
            200, (("Content-Type", "text/event-stream; charset=utf-8"),), b"{}")), "text/event-stream")

    @patch("scripts.mst_remote_mcp_discovery1159.http.client.HTTPSConnection")
    def test_public_metadata_rejects_incompatible_charset_before_body(self, factory):
        response = factory.return_value.getresponse.return_value
        response.status = 200
        response.getheaders.return_value = [("Content-Type", "application/json; charset=latin1")]
        response.getheader.side_effect = lambda name, default: (
            "application/json; charset=latin1" if name == "Content-Type" else default)
        p = remote_provider("SSI")
        with self.assertRaisesRegex(DiscoveryError, "METADATA_CONTENT_DENIED"):
            fetch_metadata("https://mcp.ssi.com.vn/.well-known/oauth-protected-resource", p)
        response.read.assert_not_called()
