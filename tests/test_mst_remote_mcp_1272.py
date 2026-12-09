import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_http1219 import ResponseEnvelope
from scripts.mst_remote_mcp_runtime1189 import ArgumentRule, ReviewedReadTool, encode_message
from scripts.mst_remote_mcp_schema1264 import SchemaDenied
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1256 import ready

def strict_inventory():
    g=ready()
    schema={"type":"object","properties":{"symbol":{"type":"string","enum":["FIXTURE"],"minLength":2}},"required":["symbol"],"additionalProperties":False}
    p=g.begin_list(NOW)
    body=encode_message({"jsonrpc":"2.0","id":p.request_id,"result":{"tools":[{"name":"fixture.read","inputSchema":schema}]}})
    i=g.complete_list(p,ResponseEnvelope(200,(("Content-Type","application/json"),),body),NOW)
    t=i.tools[0]
    return g,ReviewedReadTool("VCBS",t.name,t.schema_sha256)

class RuntimeSchemaReviewTests(unittest.TestCase):
    def test_session_rejects_incompatible_review_without_dispatch(self):
        g,t=strict_inventory()
        with patch("http.client.HTTPSConnection") as net:
            for rules in ((),(ArgumentRule("symbol","integer",(1,)),),(ArgumentRule("symbol","string",("FIXTURE","OTHER")),),(ArgumentRule("symbol","string",("FIXTURE",)),ArgumentRule("extra","string",("X",)))):
                with self.assertRaises(SchemaDenied):
                    g.review_tool(t,rules,NOW)
            review=g.review_tool(t,(ArgumentRule("symbol","string",("FIXTURE",)),),NOW)
            self.assertEqual(g.begin_read(review,{"symbol":"FIXTURE"},NOW).request_id,3)
            net.assert_not_called()
