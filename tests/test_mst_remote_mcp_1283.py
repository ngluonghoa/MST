import unittest
from scripts.mst_remote_mcp_session1254 import ObservedRuntimeDenied
from scripts.mst_remote_mcp_http1219 import ResponseEnvelope
from scripts.mst_remote_mcp_runtime1189 import encode_message
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1259 import reviewed
from test_mst_remote_mcp_1261 import reply
from test_mst_remote_mcp_1282 import output_review

class OutputRuntimeTests(unittest.TestCase):
    def test_valid_invalid_absent_and_drift(self):
        schema={"type":"object","properties":{"fixture":{"type":"integer"}},"required":["fixture"],"additionalProperties":False}
        g,r=output_review(schema)
        p=g.begin_read(r,{"symbol":"FIXTURE"},NOW)
        data,receipt=g.complete_read(p,reply(),NOW)
        self.assertEqual(data,{"fixture":1})
        self.assertIs(receipt["output_schema_conformant"],True)
        self.assertEqual(receipt["output_schema_sha256"],r.output_schema_sha256)
        self.assertFalse(receipt["source_qualified"])
        self.assertEqual(g._outputs,{})
        h,r=reviewed()
        p=h.begin_read(r,{"symbol":"FIXTURE"},NOW)
        _,receipt=h.complete_read(p,reply(),NOW)
        self.assertFalse(receipt["output_schema_conformant"])
        self.assertIsNone(receipt["output_schema_sha256"])
        for drift in (False,True):
            j,r=output_review(schema)
            p=j.begin_read(r,{"symbol":"FIXTURE"},NOW)
            bad=ResponseEnvelope(200,(("Content-Type","application/json"),),encode_message({"jsonrpc":"2.0","id":3,"result":{"structuredContent":{"fixture":"bad"}}}))
            if drift:
                j._outputs[r.tool.name]=None
                bad=reply()
            with self.assertRaises(ObservedRuntimeDenied):
                j.complete_read(p,bad,NOW)
            self.assertEqual(j.status()["phase"],"HELD")
            self.assertEqual(j._outputs,{})
