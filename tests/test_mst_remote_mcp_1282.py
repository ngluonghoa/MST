import unittest
from scripts.mst_remote_mcp_http1219 import ResponseEnvelope
from scripts.mst_remote_mcp_runtime1189 import ArgumentRule, ReviewedReadTool, encode_message
from scripts.mst_remote_mcp_output1274 import OutputDenied
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1256 import ready
from test_mst_remote_mcp_1259 import reviewed

def output_inventory(schema):
    g=ready()
    p=g.begin_list(NOW)
    body=encode_message({"jsonrpc":"2.0","id":p.request_id,"result":{"tools":[{"name":"fixture.read","inputSchema":{"type":"object"},"outputSchema":schema}]}})
    i=g.complete_list(p,ResponseEnvelope(200,(("Content-Type","application/json"),),body),NOW)
    t=i.tools[0]
    return g,ReviewedReadTool("VCBS",t.name,t.schema_sha256)

def output_review(schema):
    g,t=output_inventory(schema)
    return g,g.review_tool(t,(ArgumentRule("symbol","string",("FIXTURE",)),),NOW)

class OutputReviewTests(unittest.TestCase):
    def test_review_pin_and_absence(self):
        g,r=output_review({"type":"object","properties":{"fixture":{"type":"integer"}}})
        self.assertEqual(len(r.output_schema_sha256),64)
        self.assertIsNone(reviewed()[1].output_schema_sha256)
        g,t=output_inventory({"type":"object","allOf":[]})
        with self.assertRaises(OutputDenied):
            g.review_tool(t,(),NOW)
