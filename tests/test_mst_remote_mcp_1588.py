import unittest
from dataclasses import replace
from unittest.mock import patch
from scripts.mst_remote_mcp_token1179 import TokenDenied, prepare_refresh
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1173 import NOW


class RefreshGenerationExhaustionTests(unittest.TestCase):
    def test_no_form_when_generation_cannot_advance(self):
        lease = fixture_lease()
        self.assertEqual(prepare_refresh(replace(lease, generation=2**63 - 2), NOW).generation, 2**63 - 2)
        exhausted = replace(lease, generation=2**63 - 1)
        with patch("scripts.mst_remote_mcp_token1179.urlencode") as encode:
            with self.assertRaisesRegex(TokenDenied, "LEASE_GENERATION_DENIED"):
                prepare_refresh(exhausted, NOW)
            encode.assert_not_called()
