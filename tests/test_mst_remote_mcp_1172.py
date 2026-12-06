import unittest

from scripts.mst_remote_mcp_oauth1169 import OAuthDenied, pkce_challenge, new_pkce_verifier

class PkceTests(unittest.TestCase):
    def test_rfc_vector(self):
        self.assertEqual(pkce_challenge("dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk"),
                         "E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM")
    def test_random_and_invalid(self):
        a,b=new_pkce_verifier(),new_pkce_verifier()
        self.assertNotEqual(a,b)
        self.assertEqual(len(pkce_challenge(a)),43)
        for value in ("a"*42,"a"*129,"x"*42+"="):
            with self.assertRaises(OAuthDenied):
                pkce_challenge(value)

