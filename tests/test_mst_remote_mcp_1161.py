import unittest

from scripts.mst_remote_mcp_discovery1159 import remote_provider, resource_metadata_urls

class ResourceMetadataUrlTests(unittest.TestCase):
    def test_path_specific_then_root(self):
        self.assertEqual(resource_metadata_urls(remote_provider("VCBS")), (
            "https://ai.vcbs.com.vn/.well-known/oauth-protected-resource/api/mcp",
            "https://ai.vcbs.com.vn/.well-known/oauth-protected-resource",
        ))

    def test_ssi_path_not_vcbs(self):
        self.assertEqual(resource_metadata_urls(remote_provider("SSI"))[0],
                         "https://mcp.ssi.com.vn/.well-known/oauth-protected-resource/mcp")

