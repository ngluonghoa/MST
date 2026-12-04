import unittest
from dataclasses import replace
from fractions import Fraction as F
from test_synthetic_execution659 import T
from test_synthetic_benchmark_marks1060 import pair1060
from swing_trading.synthetic_portfolio_actions689 import Mark695
from swing_trading.synthetic_benchmark_marks1059 import evidence1061


class PairedEvidence1061Tests(unittest.TestCase):
    def test_common_instrument_mark_must_be_identical(self):
        p = pair1060()
        a = p.primary[0]
        m = Mark695("SYNTH","HOSE","r1",F(10),T,T)
        x = replace(a,buy=(replace(a.buy[0],marks=(m,)),))
        y = replace(x,buy=(replace(x.buy[0],marks=(replace(m,price=F(11)),)),))
        self.assertEqual(evidence1061(replace(p,primary=(x,),reference=(x,))),(m,))
        with self.assertRaisesRegex(ValueError,"MST_1061_EXACT_COMMON_RAW_MARK"):
            evidence1061(replace(p,primary=(x,),reference=(y,)))
