import unittest

from scripts.mst_remote_mcp_runtime1189 import RuntimeDenied, tools_page, encode_message

def tools_reply(items,cursor=None):
    return encode_message({"jsonrpc":"2.0","id":2,"result":{"tools":items,"nextCursor":cursor}})

class ToolsPageTests(unittest.TestCase):
    def test_names_and_digest(self):
        t={"name":"fixture.read","inputSchema":{"type":"object"}}
        items,cursor=tools_page(tools_reply([t],"next"),2)
        self.assertEqual(items[0].name,"fixture.read")
        self.assertEqual(len(items[0].schema_sha256),64)
        self.assertEqual(cursor,"next")
        for bad in ([t,t],[dict(t,name="bad\nname")],[dict(t,inputSchema={})]):
            with self.assertRaises(RuntimeDenied):tools_page(tools_reply(bad),2)

