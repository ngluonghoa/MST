from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_multisell739 import SellSchedule739
from swing_trading.synthetic_multisession729 import SessionEvidence729
from swing_trading.synthetic_portfolio_sales679 import initial_liquidation685
from swing_trading.vn_backtest_execution_fixture import VNAction
from test_synthetic_execution659 import T,D
from test_synthetic_portfolio676 import partial676
from test_synthetic_portfolio_sales681 import sale681
from test_synthetic_multisession730 import schedule730


def sell_schedule739():
    b = initial_liquidation685(partial676())
    s = schedule730()
    sessions = tuple(replace(e,observations=tuple(replace(q,observation_id="sell-"+q.observation_id,
                            action=VNAction.EXIT_LONG_SELL,price=D("10")) for q in e.observations))
                     for e in s.sessions)
    return SellSchedule739(b,sale681().order,s.cutoff,s.calendar_revision,sessions,True)


class SellSchedule739Tests(unittest.TestCase):
    def test_sell_schedule_reuses_exact_calendar_contract(self):
        a = sell_schedule739()
        self.assertEqual(len(a.sessions),2)
        for changes in ({"initial":None},{"order":None},{"order":schedule730().order},
                        {"complete_fixture_inventory":False},{"calendar_revision":"other"},
                        {"cutoff":T-timedelta(seconds=1)},{"sessions":a.sessions[::-1]}):
            with self.assertRaises(ValueError):
                replace(a,**changes)
