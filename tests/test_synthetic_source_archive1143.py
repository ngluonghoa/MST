import unittest
from test_synthetic_source_archive1141 import plan_fixture1141
from swing_trading.synthetic_source_archive1139 import inventory1141,counts1143,ProbeCounts1143


class Counts1143Tests(unittest.TestCase):
    def test_error_empty_denominator(self):
        self.assertEqual(counts1143(inventory1141(plan_fixture1141())),ProbeCounts1143(4,1,1,1,1))
