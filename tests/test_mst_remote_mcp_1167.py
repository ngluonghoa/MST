import unittest

from unittest.mock import patch, MagicMock
from scripts.mst_remote_mcp_discovery1159 import DiscoveryError, MetadataNotFound, remote_provider, fetch_metadata

class MetadataTransportTests(unittest.TestCase):
    @patch("scripts.mst_remote_mcp_discovery1159.http.client.HTTPSConnection")
    def test_only_get_no_redirect(self, factory):
        p = remote_provider("SSI")
        conn = factory.return_value
        response = conn.getresponse.return_value
        response.status = 200
        response.getheaders.return_value = [("Content-Type", "application/json")]
        response.getheader.side_effect = lambda key, default: "application/json" if key=="Content-Type" else default
        response.read.return_value = b'{"x":1}'
        url = "https://mcp.ssi.com.vn/.well-known/oauth-protected-resource"
        self.assertEqual(fetch_metadata(url,p),{"x":1})
        self.assertEqual(conn.request.call_args.args[:2],("GET","/.well-known/oauth-protected-resource"))
        self.assertNotIn("Authorization",conn.request.call_args.kwargs["headers"])
        response.status = 302
        with self.assertRaisesRegex(DiscoveryError,"METADATA_HTTP_DENIED"):
            fetch_metadata(url,p)
        response.status = 404
        with self.assertRaises(MetadataNotFound):
            fetch_metadata(url,p)
        conn.close.assert_called()
        with self.assertRaises(DiscoveryError):
            fetch_metadata(p.resource,p)

