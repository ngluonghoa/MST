import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_discovery1159 import *
P=remote_provider("SSI")
HOST="https://mcp.ssi.com.vn"
URL=HOST+"/.well-known/oauth-protected-resource"

class BodyFramingTests(unittest.TestCase):
    def test_declared_length_and_transfer(self):
        with patch("scripts.mst_remote_mcp_discovery1159.http.client.HTTPSConnection") as factory:
            r=factory.return_value.getresponse.return_value
            r.status=200
            r.getheaders.return_value=[]
            r.read.return_value=b'{"a":1}'
            for length,transfer in (("65537",None),("0",None),("7","chunked"),(None,"gzip"),("9",None),("7,7",None)):
                h={"Content-Type":"application/json","Content-Length":length,"Transfer-Encoding":transfer}
                r.getheader.side_effect=lambda key,default: h.get(key,default)
                with self.assertRaises(DiscoveryError):
                    fetch_metadata(URL,P)
            h={"Content-Type":"application/json","Content-Length":"7","Transfer-Encoding":None}
            self.assertEqual(fetch_metadata(URL,P),{"a":1})
