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

class ListBindingTests(unittest.TestCase):
    def test_ready_and_monotonic_list(self):
        lease=fixture_lease()
        s=ready(lease)
        p=prepare_list(s,ToolInventory(),2,NOW)
        s2,i=accept_list(p,listing(),NOW)
        self.assertTrue(i.complete)
        self.assertEqual(s2.last_id,2)
        self.assertIs(s2.lease,lease)
        for state,rid in ((s,1),(s,3),(bound(lease),2)):
            with self.assertRaises(HttpDenied): prepare_list(state,ToolInventory(),rid,NOW)
        with self.assertRaises(ValueError): accept_list(p,listing(3),NOW)
