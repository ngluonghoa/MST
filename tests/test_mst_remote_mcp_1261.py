import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_session1254 import ObservedRuntimeDenied
from scripts.mst_remote_mcp_http1219 import ResponseEnvelope
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1259 import reviewed

def reply(rid=3,session="fixture-session"):
    import json
    body={"jsonrpc":"2.0","id":rid,"result":{"structuredContent":{"fixture":1}}}
    return ResponseEnvelope(200,(("Content-Type","application/json"),
              ("Mcp-Session-Id",session)),json.dumps(body).encode())

class ObservedRuntimeReadResponseTests(unittest.TestCase):
    def test_correlated_response_no_authority_or_replay(self):
        g,r=reviewed()
        p=g.begin_read(r,{"symbol":"FIXTURE"},NOW)
        with self.assertRaises(ObservedRuntimeDenied):
            g.complete_read(replace(p),reply(),NOW)
        data,receipt=g.complete_read(p,reply(),NOW)
        self.assertEqual(data,{"fixture":1})
        for k in ("authenticated","live_market_data_read","transport_verified",
                  "source_qualified","retention_authorized","cache_publication_authorized",
                  "trading_authorized"):
            self.assertIs(receipt[k],False)
        with self.assertRaises(ObservedRuntimeDenied):
            g.complete_read(p,reply(),NOW)

    def test_wrong_session_or_rpc_terminal(self):
        for response in (reply(4),reply(session="other")):
            g,r=reviewed()
            p=g.begin_read(r,{"symbol":"FIXTURE"},NOW)
            with self.assertRaises(ObservedRuntimeDenied):
                g.complete_read(p,response,NOW)
            with self.assertRaises(ObservedRuntimeDenied):
                g.begin_read(r,{"symbol":"FIXTURE"},NOW)
