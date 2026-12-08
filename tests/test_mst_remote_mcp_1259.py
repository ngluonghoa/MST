import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_session1254 import ObservedRuntimeDenied
from scripts.mst_remote_mcp_runtime1189 import ReviewedReadTool, ArgumentRule
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1256 import ready
from test_mst_remote_mcp_1258 import inventory

def reviewed():
    g,i=inventory()
    t=i.tools[0]
    r=g.review_tool(ReviewedReadTool("VCBS",t.name,t.schema_sha256),
                    (ArgumentRule("symbol","string",("FIXTURE",)),),NOW)
    return g,r

class ObservedRuntimeReviewTests(unittest.TestCase):
    def test_explicit_same_provider_schema_and_rules(self):
        g,i=inventory()
        t=i.tools[0]
        tool=ReviewedReadTool("VCBS",t.name,t.schema_sha256)
        rules=(ArgumentRule("symbol","string",("FIXTURE",)),)
        for bad in (replace(tool,provider="DNSE"),replace(tool,schema_sha256="0"*64)):
            with self.assertRaises(ValueError):
                g.review_tool(bad,rules,NOW)
        with self.assertRaises(ObservedRuntimeDenied):
            g.review_tool(tool,rules+rules,NOW)
        self.assertEqual(len(g.review_tool(tool,rules,NOW).inventory_sha256),64)
        with self.assertRaises(ObservedRuntimeDenied):
            ready().review_tool(tool,rules,NOW)
