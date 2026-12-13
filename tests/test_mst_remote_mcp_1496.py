import unittest
from scripts.mst_remote_mcp_oauth1169 import OAuthDenied, callback_uri

class CallbackHostnameBudgetTests(unittest.TestCase):
    def test_total_hostname_length(self):
        labels = ["a"*63]*3
        valid = "https://"+".".join(labels+["b"*61])+"/cb"
        invalid = "https://"+".".join(labels+["b"*62])+"/cb"
        self.assertEqual(callback_uri(valid),valid)
        with self.assertRaisesRegex(OAuthDenied,"CALLBACK_URI_DENIED"):
            callback_uri(invalid)
