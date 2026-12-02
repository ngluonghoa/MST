"""§629 permit the complete locked variant manifest in a frozen candidate profile."""
import unittest
from swing_trading.candidate_inventory589 import keys589
from swing_trading.engine import BaselinePreviewRequest375
from swing_trading.unified_mode459 import configuration_digest, MAX_VARIANT_REQUESTS629
from test_unified_mode459 import profile

class VariantProfile629Tests(unittest.TestCase):
    def test_full_manifest_is_digestible_but_larger_inventory_is_not(self):
        requests=tuple(BaselinePreviewRequest375(k.zone_id,k.strategy,k.variant_id,None)
                       for k in keys589())
        self.assertEqual(len(requests),MAX_VARIANT_REQUESTS629)
        self.assertGreater(len(requests),32)
        p=profile(requests)
        self.assertEqual(p.configuration_sha256,configuration_digest(requests))
        self.assertNotEqual(p.configuration_sha256,configuration_digest(requests[:-1]))
        with self.assertRaises(ValueError):
            configuration_digest(requests+(requests[0],))
