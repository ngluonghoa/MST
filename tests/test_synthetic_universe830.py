from dataclasses import replace
import unittest
from swing_trading.synthetic_universe829 import Instrument829,Listing830,ListingEvent830
from test_synthetic_temporal809 import day


def event830(key="a",symbol="AAA",state=Listing830.LISTED,effective=0,known=0,revision="r1"):
    return ListingEvent830(Instrument829(key,"HOSE"),symbol,state,day(effective),day(known),revision)


class Listing830Tests(unittest.TestCase):
    def test_known_and_effective_clocks_are_independent(self):
        e = event830(effective=2,known=1)
        self.assertLess(e.known_at,e.effective_at)
        self.assertGreater(event830(effective=1,known=2).known_at,day(1))
        for changes in ({"symbol":""},{"revision_id":""},{"state":"LISTED"},
                        {"effective_at":day(0).replace(tzinfo=None)}):
            with self.assertRaises(ValueError):
                replace(e,**changes)
