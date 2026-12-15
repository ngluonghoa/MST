from dataclasses import replace
from decimal import Decimal
import unittest
from scripts import mst_product_walkforward1684 as p
from test_mst_product_backtest_1662 import source
from test_source_quality import m

class TrainingEvidenceTests(unittest.TestCase):
    def test_causal_training_and_value_binding(self):
        s=source();w=p.FoldWindow(1,(m(20),m(30)),(m(50),),0,0)
        a=p.training_evidence(s,w)
        self.assertEqual((a.ready_frames,a.blocked_frames),(1,1))
        row=s.rows[0]
        b=source((replace(row,open=row.open+Decimal("0.01")),))
        self.assertNotEqual(a.digest,p.training_evidence(b,w).digest)
