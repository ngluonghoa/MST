import unittest
from scripts import mst_product_walkforward1684 as p
from test_source_quality import m

class WindowBuilder(unittest.TestCase):
    def test_rolling_purges_overlapping_label(self):
        w=p.build_windows(tuple(m(i) for i in range(1,13)),train_count=3,score_count=2,
                          horizon_seconds=120,embargo_seconds=60,expanding=False)
        self.assertEqual(w[0].train,(m(1),m(2),m(3)))
        self.assertEqual(w[0].score,(m(6),m(7)))
        self.assertEqual(w[1].score,(m(8),m(9)))
        self.assertEqual(w[1].train,(m(3),m(4),m(5)))
    def test_incomplete_windows_denied(self):
        with self.assertRaises(p.WalkForwardDenied):
            p.build_windows((m(1),m(2)),train_count=2,score_count=1,
                            horizon_seconds=0,embargo_seconds=0,expanding=True)
