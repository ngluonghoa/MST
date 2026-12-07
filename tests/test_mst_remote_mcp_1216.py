import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_discovery1159 import *
P=remote_provider("SSI")
HOST="https://mcp.ssi.com.vn"
URL=HOST+"/.well-known/oauth-protected-resource"

class HeaderTests(unittest.TestCase):
    def test_duplicate_framing(self):
        with patch("scripts.mst_remote_mcp_discovery1159.http.client.HTTPSConnection") as factory:
            r=factory.return_value.getresponse.return_value
            r.status=200
            for name in ("Content-Type","Content-Encoding","Content-Length","Transfer-Encoding"):
                r.getheaders.return_value=[(name,"one"),(name.lower(),"two")]
                with self.assertRaisesRegex(DiscoveryError,"METADATA_CONTENT_DENIED"):
                    fetch_metadata(URL,P)
            r.read.assert_not_called()
