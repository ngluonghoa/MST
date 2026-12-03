import unittest
from dataclasses import replace
from datetime import timedelta
from functools import lru_cache
from test_synthetic_multi_cycles1032 import chain1032
from swing_trading.synthetic_multi_cycles1029 import Chain1032
from swing_trading.synthetic_chain_benchmark1049 import Benchmark1049, Study1050


@lru_cache(maxsize=1)
def study1050():
    c = chain1032()
    b = Benchmark1049("fixture-paired-v1", "c"*64, c.cycles[0].plan.buys.plan.config.frozen_utc)
    return Study1050(c, c, b)


class MatchedStudy1050Tests(unittest.TestCase):
    def test_exact_cycle_inventory_and_pre_study_freeze(self):
        s = study1050()
        with self.assertRaisesRegex(ValueError, "MST_1050_MATCHED_CYCLE_COUNT"):
            replace(s, reference=Chain1032(s.reference.cycles[:1]))
        b = replace(s.benchmark, frozen_utc=s.benchmark.frozen_utc+timedelta(seconds=1))
        with self.assertRaisesRegex(ValueError, "MST_1050_PRE_STUDY_FREEZE"):
            replace(s, benchmark=b)
