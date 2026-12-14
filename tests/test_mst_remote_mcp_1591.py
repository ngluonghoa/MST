import unittest
from unittest.mock import Mock
from scripts.mst_remote_mcp_evidence1239 import EvidenceDenied, build_bundle
from test_mst_remote_mcp_1239 import reader


class MetadataRunIdentityBoundTests(unittest.TestCase):
    def test_oversized_run_denied_before_reader(self):
        self.assertEqual(build_bundle(1, 1, "a" * 40, reader)["run"], 1)
        remote = Mock()
        for run in (2**63, 1 << 300000):
            with self.assertRaisesRegex(EvidenceDenied, "METADATA_RUN_IDENTITY_DENIED"):
                build_bundle(run, 1, "a" * 40, remote)
        remote.assert_not_called()
