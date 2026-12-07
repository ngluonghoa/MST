import unittest
from scripts.mst_remote_mcp_http1219 import *

def reply(body=b'{"jsonrpc":"2.0","id":1,"result":{}}',headers=(("Content-Type","application/json"),),status=200):
    return ResponseEnvelope(status,headers,body)

class JsonReplyTests(unittest.TestCase):
    def test_status_media_and_id(self):
        self.assertEqual(json_response(reply(),1),reply().body)
        for r in (reply(status=302),reply(headers=(("Content-Type","text/html"),)),reply(headers=())):
            with self.assertRaises(HttpDenied): json_response(r,1)
        with self.assertRaises(ValueError): json_response(reply(),2)
