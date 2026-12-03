from dataclasses import replace
import unittest
from swing_trading.synthetic_temporal809 import assignment812,Disposition812,Fold809
from test_synthetic_temporal809 import day
from test_synthetic_temporal810 import plan810
from test_synthetic_temporal811 import sample811


class Assignment812Tests(unittest.TestCase):
    def test_all_dispositions_and_exact_boundary(self):
        p = plan810()
        cases = ((0,1,9,Disposition812.ELIGIBLE),(3,4,9,Disposition812.PURGED),
                 (4,5,9,Disposition812.EMBARGO),(15,16,16,Disposition812.OUTSIDE),
                 (5,6,5,Disposition812.NOT_KNOWN),(10,11,20,Disposition812.HOLDOUT_SEALED))
        for a,b,cut,expected in cases:
            self.assertIs(assignment812(p,sample811("x",a,b),day(cut)).disposition,expected)
        late = replace(sample811("x",0,1),label_known_at=day(4))
        self.assertIs(assignment812(p,late,day(9)).disposition,Disposition812.PURGED)
        self.assertIs(assignment812(p,sample811("x",10,11),day(20)).fold,Fold809.HOLDOUT)
