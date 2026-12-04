import unittest
from functools import lru_cache
from test_synthetic_benchmark_bundle1099 import input1099
from swing_trading.synthetic_benchmark_bundle1099 import views1100


@lru_cache(maxsize=1)
def views_fixture1100():
    return views1100(input1099())


class RebuiltViews1100Tests(unittest.TestCase):
    def test_full_rebuilt_views(self):
        v = views_fixture1100()
        for report in (v.settled,v.marked,v.execution,v.costs,v.regimes):
            self.assertEqual(report.baseline_id,input1099().study.benchmark.baseline_id)
            self.assertEqual(report.decision,"NO_TRADE")
            self.assertFalse(report.historical_performance_verified)
        with self.assertRaisesRegex(ValueError,"EXACT_REVIEW_INPUT"):
            views1100(None)
