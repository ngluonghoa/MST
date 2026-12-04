import unittest
from functools import lru_cache
from test_synthetic_benchmark_bundle1099 import input1099
from test_synthetic_benchmark_bundle1107 import review_fixture1107
from swing_trading.synthetic_benchmark_detail1119 import fills1119, allocations1120, _allocation_cash1120


@lru_cache(maxsize=1)
def allocation_fixture1120():
    return allocations1120(input1099().study,fills1119(review_fixture1107()))


class Allocation1120Tests(unittest.TestCase):
    def test_flat_settled_cash_conserved(self):
        rows = allocation_fixture1120()
        self.assertTrue(rows)
        with self.assertRaisesRegex(ValueError,"LOT_CASH_AND_SHARES"):
            _allocation_cash1120(rows[1:],fills1119(review_fixture1107()))
