from dataclasses import replace
import unittest
from swing_trading.synthetic_universe829 import Listing830,visible_listings832
from test_synthetic_universe830 import event830
from test_synthetic_universe831 import universe831
from test_synthetic_temporal809 import day


class Visible832Tests(unittest.TestCase):
    def test_causal_revision_and_delisting(self):
        u = universe831()
        events = (u.events[0],event830(symbol="NEW",effective=1,known=3,revision="r2"),
                  event830(state=Listing830.DELISTED,effective=5,known=2,revision="r3"),
                  event830(symbol="NEW2",effective=1,known=4,revision="r4"))
        u = replace(u,events=events)
        self.assertEqual(visible_listings832(u,day(-1)),())
        self.assertEqual(visible_listings832(u,day(2))[0].symbol,"AAA")
        self.assertEqual(visible_listings832(u,day(3))[0].symbol,"NEW")
        self.assertEqual(visible_listings832(u,day(4))[0].symbol,"NEW2")
        self.assertIs(visible_listings832(u,day(5))[0].state,Listing830.DELISTED)
        self.assertEqual(visible_listings832(u,day(5)),visible_listings832(
            replace(u,events=tuple(reversed(events))),day(5)))
