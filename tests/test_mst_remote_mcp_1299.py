import unittest
from scripts.mst_remote_mcp_binding1294 import tool_snapshot, BindingDenied
from scripts.mst_remote_mcp_runtime1189 import ReviewedReadTool

class ToolSnapshotTests(unittest.TestCase):
    def test_detached_exact_tool_identity(self):
        tool=ReviewedReadTool("VCBS","fixture.read","a"*64)
        before=tool_snapshot(tool)
        object.__setattr__(tool,"name","fixture.other")
        self.assertNotEqual(before,tool_snapshot(tool))
        object.__setattr__(tool,"schema_sha256","bad")
        with self.assertRaises(BindingDenied):
            tool_snapshot(tool)
