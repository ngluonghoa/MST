import unittest

from dataclasses import replace
from scripts.mst_remote_mcp_runtime1189 import RuntimeDenied, ReviewedReadTool, ToolInventory, append_page, require_reviewed_tool
from test_mst_remote_mcp_1193 import tools_reply

def reviewed_fixture():
    i=append_page(ToolInventory(),tools_reply([{"name":"fixture.read","inputSchema":{"type":"object"}}]),2)
    return ReviewedReadTool("SSI",i.tools[0].name,i.tools[0].schema_sha256),i

class ReviewedToolTests(unittest.TestCase):
    def test_exact_binding(self):
        r,i=reviewed_fixture()
        require_reviewed_tool(r,"SSI",i)
        for p,j,k in (("VCBS",i,r),("SSI",replace(i,complete=False),r),("SSI",i,replace(r,schema_sha256="0"*64))):
            with self.assertRaises(RuntimeDenied):require_reviewed_tool(k,p,j)

