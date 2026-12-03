from dataclasses import replace
import unittest
from swing_trading.synthetic_universe829 import Listing830,membership833
from test_synthetic_universe830 import event830
from test_synthetic_universe831 import universe831
from test_synthetic_temporal809 import day


class Membership833Tests(unittest.TestCase):
    def test_preserves_missing_suspended_delisted_and_symbol_conflicts(self):
        u = universe831()
        rows = membership833(u,day(1))
        self.assertEqual(len(rows),3)
        self.assertTrue(rows[0].listing_eligible)
        self.assertIsNone(rows[1].listing)
        self.assertFalse(rows[1].listing_eligible)
        for state in (Listing830.SUSPENDED,Listing830.DELISTED,Listing830.NOT_LISTED):
            revised = replace(u,events=u.events+(event830(key="b",state=state,revision="rb"),))
            self.assertFalse(membership833(revised,day(1))[1].listing_eligible)
        with self.assertRaises(ValueError):
            membership833(replace(u,events=u.events+(event830(key="b"),)),day(1))
