from dataclasses import replace
import unittest
from swing_trading.synthetic_timeline719 import Timeline725, Reserve719, Freeze722, Sell723, Settle724
from test_synthetic_portfolio670 import risk670
from test_synthetic_portfolio671 import config671
from test_synthetic_portfolio676 import partial676
from test_synthetic_timeline720 import buy720
from test_synthetic_portfolio_sales682 import sale682
from test_synthetic_portfolio_sales684 import receipt684


def timeline725():
    return Timeline725(config671(),(Reserve719(risk670()),buy720(),Freeze722(partial676().as_of),
                                    Sell723(sale682()),Settle724(receipt684())))


class Timeline725Tests(unittest.TestCase):
    def test_full_ordered_replay_and_no_phase_reentry(self):
        a = timeline725()
        states = a.states()
        self.assertEqual(len(states),6)
        self.assertEqual(states[2],partial676())
        self.assertEqual(states[-1].pending_proceeds,0)
        self.assertEqual(states[-1].held_shares,0)
        for events in ((a.events[1],),(a.events[3],),a.events+(a.events[0],),
                       a.events+(a.events[2],),(None,),list(a.events)):
            with self.assertRaises(ValueError):
                replace(a,events=events)
        with self.assertRaises(ValueError):
            replace(a,config=None)
