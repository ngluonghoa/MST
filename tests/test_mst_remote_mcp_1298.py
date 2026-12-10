import unittest
from scripts.mst_remote_mcp_session1254 import ObservedRuntimeDenied
from scripts.mst_remote_mcp_runtime1189 import ReviewedReadTool
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1256 import ready
from test_mst_remote_mcp_1258 import listing, inventory

class InventorySnapshotTests(unittest.TestCase):
    def test_exposed_pagination_and_tool_drift_held(self):
        g=ready()
        p=g.begin_list(NOW)
        i=g.complete_list(p,listing(cursor="next"),NOW)
        object.__setattr__(i,"cursors",("other",))
        with self.assertRaises(ObservedRuntimeDenied):
            g.begin_list(NOW)
        self.assertEqual(g.status()["phase"],"HELD")
        h,i=inventory()
        t=i.tools[0]
        object.__setattr__(t,"name","fixture.other")
        with self.assertRaises(ObservedRuntimeDenied):
            h.review_tool(ReviewedReadTool("VCBS",t.name,t.schema_sha256),(),NOW)
        self.assertEqual(h.status()["phase"],"HELD")
