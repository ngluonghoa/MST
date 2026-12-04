import unittest
from dataclasses import replace
from functools import lru_cache
from test_synthetic_benchmark_bundle1099 import input1099
from test_synthetic_benchmark_bundle1107 import review_fixture1107
from swing_trading.synthetic_benchmark_detail1119 import details1125, _reconcile1125


@lru_cache(maxsize=1)
def detail_fixture1125():
    return details1125(input1099().study,review_fixture1107())


class Detail1125Tests(unittest.TestCase):
    def test_three_independent_fill_inventories(self):
        rows = detail_fixture1125()
        self.assertTrue(rows.fills)
        with self.assertRaisesRegex(ValueError,"EXACT_FILL_INVENTORIES"):
            _reconcile1125(replace(rows,fills=rows.fills[1:]),review_fixture1107())
