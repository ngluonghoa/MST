import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_token1179 import TokenDenied, require_token_lease
from test_mst_remote_mcp_1184 import fixture_lease


class LeaseGenerationDomainTests(unittest.TestCase):
    def test_bounded_generation(self):
        lease = fixture_lease()
        limit = 2**63 - 1
        self.assertEqual(require_token_lease(replace(lease, generation=limit)).generation, limit)
        for generation in (limit + 1, 1 << 300000):
            with self.assertRaisesRegex(TokenDenied, "LEASE_GENERATION_DENIED"):
                replace(lease, generation=generation)
            object.__setattr__(lease, "generation", generation)
            with self.assertRaisesRegex(TokenDenied, "LEASE_INVALID"):
                require_token_lease(lease)
