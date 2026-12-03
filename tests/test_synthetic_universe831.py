from dataclasses import replace
import unittest
from swing_trading.synthetic_universe829 import Instrument829,Universe831
from test_synthetic_universe830 import event830


def universe831():
    return Universe831(tuple(Instrument829(k,"HOSE") for k in ("a","b","c")),
                       (event830(),),"universe-fixture")


class Universe831Tests(unittest.TestCase):
    def test_unique_inventory_and_unambiguous_revisions(self):
        u = universe831()
        self.assertEqual(len(u.instruments),3)
        e = u.events[0]
        for changes in ({"inventory_id":""},{"instruments":()},
                        {"instruments":u.instruments+(u.instruments[0],)},
                        {"events":(e,event830(key="outside"))},
                        {"events":(e,replace(e,revision_id="other"))},
                        {"events":(e,event830(effective=1))}):
            with self.assertRaises(ValueError):
                replace(u,**changes)
