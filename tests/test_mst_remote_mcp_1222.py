import unittest
from scripts.mst_remote_mcp_http1219 import *

def reply(body=b'{"jsonrpc":"2.0","id":1,"result":{}}',headers=(("Content-Type","application/json"),),status=200):
    return ResponseEnvelope(status,headers,body)

class SseTests(unittest.TestCase):
    def test_single_result_and_reject_extra(self):
        h=(("Content-Type","text/event-stream"),)
        data=b'data: {"jsonrpc":"2.0","id":1,"result":{}}\n\n'
        self.assertEqual(sse_response(reply(data,h),1),reply().body)
        for b in (data+data,data[:-1],b"id: 1\n"+data,b"retry: 10\n"+data,b":keepalive\n\n",b"\xff\n\n"):
            with self.assertRaises(HttpDenied): sse_response(reply(b,h),1)
        with self.assertRaises(ValueError): sse_response(reply(data,h),2)
