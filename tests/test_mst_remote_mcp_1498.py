import unittest
from scripts.mst_remote_mcp_discovery1159 import AuthorizationMetadata, DiscoveryError, advertised_capabilities

class CapabilityCollisionTests(unittest.TestCase):
    def test_direct_collision_not_inferred_as_capability(self):
        root = "https://fixture.invalid"
        self.assertFalse(advertised_capabilities({},AuthorizationMetadata(root,root+"/a",root+"/t",None)).dynamic_registration)
        for e in (AuthorizationMetadata(root,root+"/a",root+"/a",None),
                  AuthorizationMetadata(root,root+"/a",root+"/t",root+"/t")):
            with self.assertRaisesRegex(DiscoveryError,"AUTHORIZATION_ENDPOINT_COLLISION"):
                advertised_capabilities({},e)
