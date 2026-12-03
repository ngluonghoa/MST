from dataclasses import replace
import unittest
from swing_trading.synthetic_gates869 import axes877
from test_synthetic_gates875 import reproduction875
from test_synthetic_gates876 import link876
from test_synthetic_temporal809 import day


class Axes877Tests(unittest.TestCase):
    def test_three_separate_evidence_axes(self):
        a,b = reproduction875(),link876()
        r = axes877(a,b)
        self.assertEqual((r.fixture_cases_matched,r.fixture_cases_incomplete),(1,15))
        self.assertEqual((r.jointly_alerted,r.matched_outcomes,r.paired_net_r_delta),(1,1,3))
        self.assertEqual((r.scan_count,r.usable_scan_count,r.missing_deliveries),(2,1,1))
        with self.assertRaises(ValueError):
            axes877(a,replace(b,registry=replace(b.registry,as_of=day(22))))
