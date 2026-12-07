import unittest

from scripts.mst_remote_mcp_runtime1189 import RuntimeDenied, ToolInventory, append_page, list_request, LegacySession, LegacyCapabilities, decode_message
from test_mst_remote_mcp_1193 import tools_reply

class InventoryTests(unittest.TestCase):
    def test_pages_and_cycles(self):
        t={"name":"fixture.read","inputSchema":{"type":"object"}}
        a=append_page(ToolInventory(),tools_reply([t],"next"),2)
        s=LegacySession(LegacyCapabilities("2025-11-25",True,False))
        self.assertEqual(decode_message(list_request(s,3,a))["params"],{"cursor":"next"})
        for body,cursor in ((tools_reply([t]),"next"),(tools_reply([],"next"),"next"),(tools_reply([]),"wrong")):
            with self.assertRaises(RuntimeDenied):append_page(a,body,2,cursor)
        end=append_page(a,tools_reply([]),2,"next")
        self.assertTrue(end.complete)
        with self.assertRaises(RuntimeDenied):list_request(s,3,end)

