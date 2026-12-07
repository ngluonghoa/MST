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

class InitializeIntentTests(unittest.TestCase):
    def test_bound_resource_and_hidden_bearer(self):
        lease=fixture_lease()
        p=prepare_initialize(lease,1,NOW)
        self.assertEqual(p.request.resource,lease.policy.client.resource)
        self.assertEqual(dict(p.request.headers)["Authorization"],"Bearer fake-access")
        self.assertNotIn("fake-access",repr(p))
        self.assertNotIn("Mcp-Session-Id",dict(p.request.headers))
        with self.assertRaises(ValueError): prepare_initialize(lease,0,NOW)
