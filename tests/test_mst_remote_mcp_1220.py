import unittest
from scripts.mst_remote_mcp_http1219 import *

def reply(body=b'{"jsonrpc":"2.0","id":1,"result":{}}',headers=(("Content-Type","application/json"),),status=200):
    return ResponseEnvelope(status,headers,body)

class FramingTests(unittest.TestCase):
    def test_exact_framing(self):
        validate_framing(reply(b"{}",(("Content-Length","2"),)))
        for headers in ((("Content-Length","2"),("content-length","2")),
                        (("Content-Length","3"),),(("Content-Encoding","gzip"),),
                        (("Transfer-Encoding","chunked"),("Content-Length","2"))):
            with self.assertRaises(HttpDenied): validate_framing(reply(b"{}",headers))
