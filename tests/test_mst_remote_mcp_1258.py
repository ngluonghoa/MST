import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_session1254 import ObservedRuntimeDenied
from scripts.mst_remote_mcp_http1219 import ResponseEnvelope
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1256 import ready

def listing(rid=2,name="fixture.read",cursor=None):
    import json
    result={"tools":[{"name":name,"inputSchema":{"type":"object"}}]}
    if cursor is not None:
        result["nextCursor"]=cursor
    return ResponseEnvelope(200,(("Content-Type","application/json"),),
              json.dumps({"jsonrpc":"2.0","id":rid,"result":result}).encode())

def inventory():
    g=ready()
    i=g.complete_list(g.begin_list(NOW),listing(),NOW)
    return g,i

class ObservedRuntimeInventoryTests(unittest.TestCase):
    def test_exact_pagination_and_completion(self):
        g=ready()
        p=g.begin_list(NOW)
        with self.assertRaises(ObservedRuntimeDenied):
            g.complete_list(replace(p),listing(cursor="next"),NOW)
        i=g.complete_list(p,listing(cursor="next"),NOW)
        self.assertFalse(i.complete)
        q=g.begin_list(NOW)
        self.assertEqual(q.request_id,3)
        self.assertIn(b'"cursor":"next"',q.request.body)
        i=g.complete_list(q,listing(3,"fixture.other"),NOW)
        self.assertTrue(i.complete)
        self.assertEqual(len(i.tools),2)
        with self.assertRaises(ObservedRuntimeDenied):
            g.begin_list(NOW)

    def test_bad_response_terminal(self):
        g=ready()
        p=g.begin_list(NOW)
        with self.assertRaises(ObservedRuntimeDenied):
            g.complete_list(p,listing(3),NOW)
        with self.assertRaises(ObservedRuntimeDenied):
            g.begin_list(NOW)
