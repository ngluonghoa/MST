import unittest
from scripts.mst_remote_mcp_token1179 import TokenDenied, SecretTokens, require_token_lease
from test_mst_remote_mcp_1184 import fixture_lease


class MissingRefreshTokenFieldTests(unittest.TestCase):
    def test_missing_is_not_explicit_absent_token(self):
        SecretTokens("fictional-access")
        lease = fixture_lease()
        self.assertIs(require_token_lease(lease), lease)
        object.__delattr__(lease.secrets, "refresh_token")
        with self.assertRaisesRegex(TokenDenied, "LEASE_INVALID"):
            require_token_lease(lease)
