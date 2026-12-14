import unittest
from scripts.mst_remote_mcp_dnse1229 import DiscoveryObservation, QualificationDenied, require_discovery_observation
from test_mst_remote_mcp_1233 import qualified

class DiscoveryObservationShapeTests(unittest.TestCase):
    def test_missing_capabilities_denied(self):
        o=qualified().observation
        object.__delattr__(o,"capabilities")
        with self.assertRaisesRegex(QualificationDenied,"DISCOVERY_IDENTITY_DENIED"):
            require_discovery_observation(o)
        self.assertIsInstance(require_discovery_observation(qualified().observation),DiscoveryObservation)
