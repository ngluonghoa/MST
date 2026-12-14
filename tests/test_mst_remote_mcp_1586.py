import tracemalloc
import unittest
from scripts.mst_remote_mcp_token1179 import TokenDenied, TokenPolicy, extract_tokens
from test_mst_remote_mcp_1170 import fixture_client


class TokenTypeAllocationTests(unittest.TestCase):
    def test_oversized_type_does_not_allocate_normalized_copy(self):
        policy = TokenPolicy(fixture_client(), "market.read", False)
        self.assertEqual(extract_tokens({"token_type": "bEaReR", "access_token": "fictional-access"}, policy).access_token, "fictional-access")
        obj = {"token_type": "X" * (4 * 1024 * 1024), "access_token": "fictional-access"}
        self.assertFalse(tracemalloc.is_tracing())
        tracemalloc.start()
        try:
            with self.assertRaisesRegex(TokenDenied, "TOKEN_TYPE_DENIED"):
                extract_tokens(obj, policy)
            _, peak = tracemalloc.get_traced_memory()
        finally:
            tracemalloc.stop()
        self.assertLess(peak, 2 * 1024 * 1024)
