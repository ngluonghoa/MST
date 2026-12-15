from datetime import timedelta
from dataclasses import replace
import unittest
from scripts import mst_product_walkforward1684 as p
from test_source_quality import m

class FoldTests(unittest.TestCase):
    def test_purge_embargo_and_no_overlap(self):
        f=p.FoldWindow(1,(m(1),m(2)),(m(10),m(11)),60,60)
        self.assertEqual(f.score[0],m(10))
        for changes in ({"score":(m(2),)},{"horizon_seconds":600},{"embargo_seconds":True},{"train":(m(2),m(1))}):
            with self.assertRaises(p.WalkForwardDenied):
                replace(f,**changes)
