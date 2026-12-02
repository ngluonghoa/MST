from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_multisell739 import replay_sales744, ReleaseInventory740, SellSchedule739
from swing_trading.synthetic_multisession729 import multi_session735, apply_reserved_buy737, SessionEvidence729
from swing_trading.synthetic_portfolio_sales679 import initial_liquidation685, ShareRelease679
from swing_trading.vn_backtest_execution_fixture import VNAction
from test_synthetic_execution659 import T,D
from test_synthetic_multisession730 import schedule730
from test_synthetic_portfolio676 import reserved676
from test_synthetic_multisell740 import inventory740


def two_sessions744():
    b = schedule730()
    base = apply_reserved_buy737(reserved676(),multi_session735(b))
    t = b.cutoff
    e = b.sessions[1]
    q = replace(e.observations[0],observation_id="sale-1",action=VNAction.EXIT_LONG_SELL,price=D("10"))
    a = replace(e,observations=(q,),observed_through=e.session.closed_utc)
    end = t+timedelta(hours=6)
    s = replace(e.session,session_index=3,opened_utc=end,closed_utc=end+timedelta(hours=4))
    q2 = replace(q,observation_id="sale-2",session_index=3,event_utc=end,known_utc=end)
    c = SessionEvidence729(s,e.terms,(q2,),end,"fixture-sale")
    order = replace(b.order,order_id="exit",alert_id="exit",action=VNAction.EXIT_LONG_SELL,submitted_utc=t)
    schedule = SellSchedule739(initial_liquidation685(base),order,end,"calendar",(a,c),True)
    return ReleaseInventory740(schedule,tuple(ShareRelease679(l,"known-release",i+2,t)
                                               for i,l in enumerate(base.lots)))


class Replay744Tests(unittest.TestCase):
    def test_two_session_partial_fills_respect_settlement_and_fifo(self):
        a = two_sessions744()
        records,state = replay_sales744(a)
        self.assertEqual(tuple(x.proof.remaining for x in records),(200,100))
        self.assertEqual(tuple(x.proof.fill.shares for x in records),(100,100))
        self.assertEqual(state.held_shares,0)
        self.assertEqual(state.pending_proceeds,sum(x.proceeds for x in records))
        self.assertEqual(state.available_cash,a.schedule.initial.available_cash)
        self.assertEqual(replay_sales744(a,before=a.schedule.cutoff)[0],records[:1])
        self.assertEqual(len(replay_sales744(inventory740())[0]),1)
        with self.assertRaises(ValueError):
            replay_sales744(a,before=T)
        with self.assertRaises(ValueError):
            replay_sales744(None)
