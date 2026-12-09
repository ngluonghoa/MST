import unittest
from scripts.mst_remote_mcp_session1254 import ObservedRuntimeDenied
from scripts.mst_remote_mcp_http1219 import ResponseEnvelope
from scripts.mst_remote_mcp_runtime1189 import encode_message
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1259 import reviewed

def result_reply(result,rid=3):
    return ResponseEnvelope(200,(("Content-Type","application/json"),),encode_message({"jsonrpc":"2.0","id":rid,"result":result}))

class RepresentationRuntimeTests(unittest.TestCase):
    def test_matching_absent_and_contradictory_text(self):
        for present in (True,False):
            g,r=reviewed()
            p=g.begin_read(r,{"symbol":"FIXTURE"},NOW)
            result={"structuredContent":{"fixture":1}}
            if present:
                result["content"]=[{"type":"text","text":'{"fixture":1}'}]
            data,receipt=g.complete_read(p,result_reply(result),NOW)
            self.assertEqual(data,{"fixture":1})
            self.assertIs(receipt["content_present"],present)
            self.assertIs(receipt["content_agreement_verified"],present)
            self.assertFalse(receipt["transport_verified"])
        for result in ({"structuredContent":{"fixture":1},"content":[{"type":"text","text":'{"fixture":2}'}]},
                       {"structuredContent":{"fixture":1},"_meta":{"hint":"private"}},
                       {"structuredContent":{"fixture":[0]*251}}):
            g,r=reviewed()
            p=g.begin_read(r,{"symbol":"FIXTURE"},NOW)
            with self.assertRaises(ObservedRuntimeDenied):
                g.complete_read(p,result_reply(result),NOW)
            self.assertEqual(g.status()["phase"],"HELD")
            self.assertIsNone(g._value)
            self.assertIsNone(g._pending)
