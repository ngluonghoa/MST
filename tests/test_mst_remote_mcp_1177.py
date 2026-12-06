import unittest

from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlencode
from scripts.mst_remote_mcp_oauth1169 import CallbackConsumer, OAuthDenied, new_session
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1173 import NOW

class CallbackConsumerTests(unittest.TestCase):
    def test_two_competing_callbacks_one_consumed(self):
        s=new_session(fixture_client(),NOW)
        consumer=CallbackConsumer(s)
        url=s.client.redirect_uri+"?"+urlencode({"state":s.state,"iss":s.client.issuer,"code":"fake"})
        def attempt(_):
            try:
                consumer.consume(url,NOW)
                return True
            except OAuthDenied:
                return False
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(sorted(pool.map(attempt,range(2))),[False,True])

