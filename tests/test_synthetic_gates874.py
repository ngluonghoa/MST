from dataclasses import replace
import unittest
from swing_trading.synthetic_gates869 import Case869, FixtureState874, cases874
from test_synthetic_gates873 import registry873
from test_synthetic_gates872 import observation872


class Cases874Tests(unittest.TestCase):
    def test_explicit_missing_mismatch_and_unplanned(self):
        r = registry873()
        rows = {x.case:x for x in cases874(r)}
        self.assertEqual(len(rows),16)
        self.assertEqual(rows[Case869.BT01].state,FixtureState874.MATCHED_BYTES)
        self.assertEqual(rows[Case869.BT16].state,FixtureState874.NOT_OBSERVED)
        self.assertEqual(rows[Case869.BT14].state,FixtureState874.UNPLANNED)
        changed = cases874(replace(r, observations=(observation872(actual=b"wrong"),)))
        self.assertEqual(changed[0].state,FixtureState874.MISMATCH)
        self.assertEqual(changed[0].mismatched,1)
