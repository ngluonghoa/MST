import unittest
from dataclasses import replace
from functools import lru_cache
from test_synthetic_benchmark_marks1062 import fixture1062
from test_synthetic_benchmark_regime1089 import paired1089
from swing_trading.synthetic_benchmark_bundle1099 import ReviewInput1099
from swing_trading.synthetic_experiment709 import BootstrapPolicy716


@lru_cache(maxsize=1)
def input1099():
    p = paired1089()
    _, marks = fixture1062()
    return ReviewInput1099(p.study,marks,p,BootstrapPolicy716(11,200,True))


class ReviewInput1099Tests(unittest.TestCase):
    def test_common_evidence_and_foreign_study_rejected(self):
        i = input1099()
        self.assertEqual(i.study,i.regimes.study)
        with self.assertRaisesRegex(ValueError,"EXACT_REGIME_BINDING"):
            replace(i,study=replace(i.study,benchmark=replace(i.study.benchmark,baseline_id="foreign")))
        with self.assertRaisesRegex(ValueError,"EXACT_MARK_INVENTORY"):
            replace(i,marks=replace(i.marks,primary=i.marks.primary[:1],reference=i.marks.reference[:1]))
        with self.assertRaisesRegex(ValueError,"EXACT_BOOTSTRAP_POLICY"):
            replace(i,policy=None)
