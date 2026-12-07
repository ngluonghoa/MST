import unittest

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from scripts.mst_remote_mcp_token1179 import TokenDenied, InMemoryRefreshGuard
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1187 import rotation_body
from test_mst_remote_mcp_1173 import NOW

class RefreshGuardTests(unittest.TestCase):
    def test_single_pending_and_stale_result(self):
        g=InMemoryRefreshGuard(fixture_lease())
        def attempt(_):
            try:
                return g.begin(NOW)
            except TokenDenied:
                return None
        with ThreadPoolExecutor(max_workers=2) as p:
            results=list(p.map(attempt,range(2)))
        intents=[i for i in results if i is not None]
        self.assertEqual(len(intents),1)
        i=intents[0]
        with self.assertRaises(TokenDenied):
            g.complete(replace(i),rotation_body(),NOW)
        self.assertEqual(g.complete(i,rotation_body(),NOW).generation,1)
        with self.assertRaises(TokenDenied):
            g.complete(i,rotation_body(),NOW)

    def test_ambiguous_and_invalid_response_hold(self):
        for ambiguous in (True,False):
            g=InMemoryRefreshGuard(fixture_lease())
            i=g.begin(NOW)
            if ambiguous:
                g.abandon_ambiguous(i)
            else:
                with self.assertRaises(TokenDenied):
                    g.complete(i,b'{"error":"invalid_grant"}',NOW)
            with self.assertRaises(TokenDenied):
                g.begin(NOW)

