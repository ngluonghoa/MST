import unittest
from functools import lru_cache
from dataclasses import replace
from test_synthetic_chain_benchmark1050 import study1050
from test_synthetic_multi_cycles1037 import marks1037
from swing_trading.synthetic_benchmark_marks1059 import PairedMarks1059, marked1062


@lru_cache(maxsize=1)
def fixture1062():
    s = study1050()
    m = marks1037(s.primary)
    return s,PairedMarks1059(m,m)


@lru_cache(maxsize=1)
def paths1062():
    return marked1062(*fixture1062())


class PairedPaths1062Tests(unittest.TestCase):
    def test_full_observed_self_control_and_inventory(self):
        s,p = fixture1062()
        r = paths1062()
        self.assertEqual(r.primary,r.reference)
        self.assertEqual(r.primary.rows[0].equity,s.primary.initial_cash)
        self.assertEqual(r.primary.rows[-1].equity,s.primary.final_cash)
        with self.assertRaisesRegex(ValueError,"MST_1062_EXACT_STUDY_MARK_INVENTORY"):
            marked1062(s,replace(p,primary=p.primary[:1],reference=p.reference[:1]))
