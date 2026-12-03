import unittest
from dataclasses import replace
from swing_trading.synthetic_multi_cycles1029 import CycleMarks1037
from swing_trading.synthetic_benchmark_marks1059 import PairedMarks1059


class PairedMarks1059Tests(unittest.TestCase):
    def test_exact_inventory_and_explicit_equal_freshness(self):
        m = CycleMarks1037((),(),0)
        p = PairedMarks1059((m,),(m,))
        for change in ({"reference":()},{"reference":(replace(m,max_age_seconds=1),)},
                       {"reference":(replace(m,max_age_seconds=False),)}):
            with self.assertRaises(ValueError):
                replace(p,**change)
