import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_http1219 import *
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1173 import NOW

def init_reply():
    return ResponseEnvelope(200,(("Content-Type","application/json"),("Mcp-Session-Id","fake-session")),
        b'{"jsonrpc":"2.0","id":1,"result":{"protocolVersion":"2025-11-25","capabilities":{"tools":{}},"serverInfo":{"name":"fixture","version":"1"}}}')

def bound(lease):
    return accept_initialize(prepare_initialize(lease,1,NOW),init_reply(),NOW)

def ready(lease):
    s=bound(lease)
    return accept_initialized(s,prepare_initialized(s,NOW),ResponseEnvelope(202,(),b""),NOW)

def listing(request_id=2, cursor=None):
    import json
    obj={"tools":[{"name":"fixture.read","inputSchema":{"type":"object"}}]}
    if cursor is not None: obj["nextCursor"]=cursor
    return ResponseEnvelope(200,(("Content-Type","application/json"),),json.dumps({"jsonrpc":"2.0","id":request_id,"result":obj}).encode())

class InitializedTests(unittest.TestCase):
    def test_notification_and_session_change(self):
        s=bound(fixture_lease())
        w=prepare_initialized(s,NOW)
        self.assertEqual(dict(w.headers)["Mcp-Session-Id"],"fake-session")
        self.assertTrue(accept_initialized(s,w,ResponseEnvelope(202,(),b""),NOW).ready)
        with self.assertRaises(HttpDenied):
            accept_initialized(s,w,ResponseEnvelope(202,(("Mcp-Session-Id","other"),),b""),NOW)
        with self.assertRaises(HttpDenied): prepare_initialized(ready(s.lease),NOW)
