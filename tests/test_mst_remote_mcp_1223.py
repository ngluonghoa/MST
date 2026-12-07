import unittest
from scripts.mst_remote_mcp_http1219 import *

def reply(body=b'{"jsonrpc":"2.0","id":1,"result":{}}',headers=(("Content-Type","application/json"),),status=200):
    return ResponseEnvelope(status,headers,body)

class NotificationTests(unittest.TestCase):
    def test_notification_no_body(self):
        notification_response(reply(b"",(),202))
        for r in (reply(b"{}",(),202),reply(b"",(),200),reply(b"",(),302)):
            with self.assertRaises(HttpDenied): notification_response(r)
