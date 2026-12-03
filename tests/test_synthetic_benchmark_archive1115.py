import unittest
from dataclasses import replace
from test_synthetic_benchmark_archive1114 import bound_fixture1114
from swing_trading.synthetic_benchmark_archive1109 import inventory1115


class ArchiveInventory1115Tests(unittest.TestCase):
    def test_exact_component_identity_and_invalid_digest(self):
        b = bound_fixture1114()
        rows = inventory1115(b)
        self.assertEqual(tuple(k for k,_ in rows),("costs","execution","marked","regimes","settled"))
        self.assertEqual(dict(rows)["marked"],b.review.views.marked.digest)
        v = b.review.views
        with self.assertRaisesRegex(ValueError,"EXACT_COMPONENT_DIGEST"):
            inventory1115(replace(b,review=replace(b.review,views=replace(v,marked=replace(v.marked,digest="bad")))))
        with self.assertRaisesRegex(ValueError,"EXACT_BOUND_REVIEW"):
            inventory1115(None)
