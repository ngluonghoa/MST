import unittest
from swing_trading.synthetic_temporal809 import counts814
from test_synthetic_temporal809 import day
from test_synthetic_temporal810 import plan810
from test_synthetic_temporal811 import sample811


class Counts814Tests(unittest.TestCase):
    def test_attrition_and_no_holdout_scoring(self):
        samples = tuple(sample811(str(i),a,b) for i,(a,b) in enumerate(
            ((0,1),(3,4),(4,5),(5,6),(10,11),(15,16))))
        result = counts814(plan810(),samples,day(9))
        self.assertEqual(result.total,6)
        self.assertEqual((result.embargo,result.outside),(1,1))
        self.assertEqual((result.folds[0].eligible,result.folds[0].purged),(1,1))
        self.assertEqual(result.folds[2].sealed,1)
        self.assertTrue(result.pre_holdout_ready)
        self.assertFalse(counts814(plan810(),samples,day(5)).pre_holdout_ready)
        self.assertFalse(counts814(plan810(),(),day(9)).pre_holdout_ready)
