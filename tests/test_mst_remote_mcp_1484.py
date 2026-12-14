import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_observed1244 import observed_bundle, ObservedDenied, RUN, JOB, ARTIFACT, CHECKOUT

class ObservedDigestBudgetTests(unittest.TestCase):
    def test_oversized_body_not_hashed(self):
        with patch("scripts.mst_remote_mcp_observed1244.sha256") as digest:
            with self.assertRaisesRegex(ObservedDenied, "OBSERVED_IDENTITY_DENIED"):
                observed_bundle(RUN,JOB,ARTIFACT,CHECKOUT,b"x"*65537)
            digest.assert_not_called()
