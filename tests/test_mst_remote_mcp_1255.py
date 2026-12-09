import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_session1254 import ObservedRuntime, ObservedRuntimeDenied
from scripts.mst_remote_mcp_http1219 import ResponseEnvelope
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1251 import lease

def init_reply(mutable=False, supported=True):
    import json
    caps={"tools":{"listChanged":mutable}} if supported else {}
    body={"jsonrpc":"2.0","id":1,"result":{"protocolVersion":"2025-11-25",
          "capabilities":caps,"serverInfo":{"name":"fixture","version":"1"}}}
    return ResponseEnvelope(200,(("Content-Type","application/json"),("Mcp-Session-Id","fixture-session")),
                            json.dumps(body).encode())

def initialized():
    g=ObservedRuntime(lease(),NOW)
    p=g.begin_initialize(1,NOW)
    g.complete_initialize(p,init_reply(),NOW)
    return g

class ObservedRuntimeInitializeResponseTests(unittest.TestCase):
    def test_pending_identity_and_one_use(self):
        g=ObservedRuntime(lease(),NOW)
        p=g.begin_initialize(1,NOW)
        with self.assertRaises(ObservedRuntimeDenied):
            g.complete_initialize(replace(p),init_reply(),NOW)
        g.complete_initialize(p,init_reply(),NOW)
        with self.assertRaises(ObservedRuntimeDenied):
            g.complete_initialize(p,init_reply(),NOW)

    def test_unsupported_and_mutable_terminal(self):
        for reply in (init_reply(mutable=True),init_reply(supported=False)):
            g=ObservedRuntime(lease(),NOW)
            p=g.begin_initialize(1,NOW)
            with self.assertRaises(ObservedRuntimeDenied):
                g.complete_initialize(p,reply,NOW)
            with self.assertRaises(ObservedRuntimeDenied):
                g.begin_initialize(1,NOW)
