import unittest

from scripts.mst_remote_mcp_oauth1169 import OAuthDenied, callback_uri

class CallbackUriTests(unittest.TestCase):
    def test_exact_https(self):
        u = "https://callback.example.test/mst/oauth"
        self.assertEqual(callback_uri(u), u)
    def test_unsafe(self):
        for u in ("http://callback.example.test/mst", "https://*.example.test/mst",
                  "https://a@callback.example.test/mst", "https://127.0.0.1/mst",
                  "https://callback.example.test/mst?", "https://callback.example.test/mst#",
                  "https://callback.example.test/mst/%2e", "https://callback.example.test/mst/../x",
                  "https://callback.example.test:443/mst", "https://callback.example.test/"):
            with self.subTest(u=u), self.assertRaises(OAuthDenied):
                callback_uri(u)

