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

class InventoryGuardTests(unittest.TestCase):
    def test_pagination_binding_and_hold(self):
        g=InventoryGuard(ready(fixture_lease()))
        p=g.begin(NOW)
        with self.assertRaises(HttpDenied): g.begin(NOW)
        i=g.complete(p,listing(cursor="next"),NOW)
        self.assertFalse(i.complete)
        q=g.begin(NOW)
        self.assertEqual(q.request_id,3)
        self.assertIn(b'"cursor":"next"',q.request.body)
        g.abandon_ambiguous(q)
        with self.assertRaises(HttpDenied): g.begin(NOW)
        with self.assertRaises(HttpDenied): g.complete(q,listing(3),NOW)
    def test_bad_response_terminal_and_completed_inventory(self):
        g=InventoryGuard(ready(fixture_lease()))
        p=g.begin(NOW)
        with self.assertRaises(ValueError): g.complete(p,listing(3),NOW)
        with self.assertRaises(HttpDenied): g.begin(NOW)
        h=InventoryGuard(ready(fixture_lease()))
        q=h.begin(NOW)
        self.assertTrue(h.complete(q,listing(),NOW).complete)
        with self.assertRaises(HttpDenied): h.begin(NOW)
