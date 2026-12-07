import unittest

from scripts.mst_remote_mcp_token1179 import TokenDenied, token_response

class TokenEnvelopeTests(unittest.TestCase):
    def test_response_and_errors(self):
        self.assertEqual(token_response(b'{"access_token":"fake","token_type":"Bearer"}')["access_token"],"fake")
        for body,code in ((b'{"error":"sensitive"}',"TOKEN_GRANT_DENIED"),
                          (b'{"error":"x","access_token":"fake"}',"TOKEN_RESPONSE_AMBIGUOUS"),
                          (b'{"access_token":"a","access_token":"b"}',"TOKEN_RESPONSE_INVALID"),
                          (b'{}',"TOKEN_RESPONSE_INCOMPLETE")):
            with self.assertRaisesRegex(TokenDenied,code):
                token_response(body)

