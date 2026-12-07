import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_discovery1159 import *
P=remote_provider("SSI")
HOST="https://mcp.ssi.com.vn"
URL=HOST+"/.well-known/oauth-protected-resource"

class MetadataRouteTests(unittest.TestCase):
    def test_unrecognized_well_known_never_network(self):
        with patch("scripts.mst_remote_mcp_discovery1159.http.client.HTTPSConnection") as factory:
            for suffix in ("/.well-known/other","/.well-known/oauth-protected-resource-other","/other/.well-known/oauth-authorization-server"):
                with self.assertRaisesRegex(DiscoveryError,"METADATA_PATH_DENIED"):
                    fetch_metadata(HOST+suffix,P)
            factory.assert_not_called()
