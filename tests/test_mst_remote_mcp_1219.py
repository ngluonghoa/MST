import unittest
from scripts.mst_remote_mcp_http1219 import *

def reply(body=b'{"jsonrpc":"2.0","id":1,"result":{}}',headers=(("Content-Type","application/json"),),status=200):
    return ResponseEnvelope(status,headers,body)

class EnvelopeTests(unittest.TestCase):
    def test_bounds_and_redaction(self):
        r=reply(b"fictional-secret",(("Mcp-Session-Id","fictional-session"),))
        self.assertNotIn("fictional",repr(r))
        for args in ((True,(),b""),(200,(),b"x"*65537),(200,(("bad name","x"),),b""),
                     (200,(("x","bad\nvalue"),),b""),(200,(("x","y"),)*65,b"")):
            with self.assertRaises(HttpDenied): ResponseEnvelope(*args)
