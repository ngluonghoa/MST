import unittest
from unittest.mock import Mock, patch
from scripts.mst_remote_mcp_discovery1159 import DiscoveryError, _first_metadata, discovery_provider, resource_metadata_urls

class CandidateUrlPreflightTests(unittest.TestCase):
    def test_oversized_candidate_denied_before_dispatch_validation(self):
        p = discovery_provider("SSI")
        reader = Mock(return_value={})
        valid = resource_metadata_urls(p)[0]
        self.assertEqual(_first_metadata((valid,), p, reader), {})
        reader.reset_mock()
        with patch("scripts.mst_remote_mcp_discovery1159.require_provider_url") as validate:
            with self.assertRaisesRegex(DiscoveryError, "URL_DENIED"):
                _first_metadata((valid, "x"*2049), p, reader)
            validate.assert_not_called()
        reader.assert_not_called()
