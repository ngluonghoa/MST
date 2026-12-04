import unittest
from dataclasses import replace
from fractions import Fraction
from test_synthetic_benchmark_bundle1107 import review_fixture1107
from swing_trading.synthetic_benchmark_detail1119 import fills1119


class Fill1119Tests(unittest.TestCase):
    def test_qualified_identity_and_cash(self):
        rows = fills1119(review_fixture1107())
        self.assertTrue(rows)
        self.assertEqual({r.arm for r in rows},{"primary","reference"})
        self.assertEqual(len(rows),len({r.key for r in rows}))
        with self.assertRaisesRegex(ValueError,"EXACT_CASH"):
            replace(rows[0],cost=replace(rows[0].cost,cash_delta=rows[0].cost.cash_delta+Fraction(1)))
