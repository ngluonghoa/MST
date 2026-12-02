from dataclasses import replace
from datetime import timedelta
from fractions import Fraction
import unittest
from swing_trading.synthetic_cycles749 import ClosedCycle749
from swing_trading.synthetic_portfolio669 import BuyRisk670, BuyProof669
from swing_trading.synthetic_execution659 import simulate_fill665,simulate_settled_sell668
from swing_trading.synthetic_portfolio_sales679 import ShareRelease679,SaleAllocation680,SaleProof681,SaleRecord682,CashReleaseTerms683,CashReceipt684
from swing_trading.synthetic_timeline719 import Reserve719,Buy720,Freeze722,Sell723,Settle724,Timeline725
from swing_trading.synthetic_experiment709 import SubmissionInventory709,OrderHistory710,OrderBook711,ReconciledBook713
from swing_trading.synthetic_portfolio_metrics699 import MetricScope699
from swing_trading.vn_backtest_execution_fixture import VNAction
from test_synthetic_execution659 import T,D
from test_synthetic_portfolio670 import risk670
from test_synthetic_portfolio671 import config671
from test_synthetic_execution662 import session662
from test_synthetic_execution663 import liquidity663


def cycle749(prefix="first", config=None):
    config = config671() if config is None else config
    t = config.frozen_utc
    sell_at = t+timedelta(days=1)
    cash_at = t+timedelta(days=2)
    risk = risk670()
    order = replace(risk.order,plan=replace(risk.order.plan,frozen_utc=t),
                    alert_id=prefix+"-buy-alert",order_id=prefix+"-buy",shares=100,
                    alert_utc=t,submitted_utc=t,expires_utc=t+timedelta(hours=4))
    terms = replace(risk.terms,known_utc=t,effective_from=t,effective_until=t+timedelta(days=3))
    risk = replace(risk,order=order,terms=terms,known_utc=t)
    session = replace(session662(),known_utc=t,opened_utc=t,closed_utc=t+timedelta(hours=4))
    q = replace(liquidity663(),observation_id=prefix+"-buy-fill",event_utc=t,known_utc=t)
    f = simulate_fill665(order,terms,session,(q,),t,remaining=100,complete_inventory=True)
    proof = BuyProof669(order,terms,session,(q,),t,100,True,f)
    events = (Reserve719(risk),Buy720(proof),Freeze722(t))
    base = Timeline725(config,events).states()[-1]
    release = ShareRelease679(base.base.lots[0],"release",2,t)
    sell = replace(order,action=VNAction.EXIT_LONG_SELL,order_id=prefix+"-sell",
                   alert_id=prefix+"-sell-alert",alert_utc=sell_at,submitted_utc=sell_at,
                   expires_utc=sell_at+timedelta(hours=4))
    session2 = replace(session,session_index=2,opened_utc=sell_at,closed_utc=sell_at+timedelta(hours=4))
    q2 = replace(q,observation_id=prefix+"-sell-fill",action=VNAction.EXIT_LONG_SELL,
                 session_index=2,event_utc=sell_at,known_utc=sell_at,price=D("10"))
    inventory = (release.snapshot(0,sell_at),)
    sf = simulate_settled_sell668(sell,terms,session2,inventory,(q2,),sell_at,
                                 remaining=100,complete_inventory=True)
    sale = SaleRecord682(SaleProof681(sell,terms,session2,inventory,(q2,),sell_at,100,True,sf),
                         (SaleAllocation680(release,100),),(release,))
    receipt = CashReceipt684(CashReleaseTerms683(sale,"cash-release",3,sell_at),3,cash_at,cash_at)
    timeline = Timeline725(config,events+(Sell723(sale),Settle724(receipt)))
    final = timeline.states()[-1]
    scope = MetricScope699(final,"metrics",final.as_of)
    submissions = SubmissionInventory709(scope,"submitted",(order,sell),True)
    book = ReconciledBook713(OrderBook711(submissions,(OrderHistory710(order,(f,),None,final.as_of),
                                                        OrderHistory710(sell,(sf,),None,final.as_of))))
    return ClosedCycle749(timeline,book)


class Cycle749Tests(unittest.TestCase):
    def test_closed_cycle_exact_replay_and_settled_capital(self):
        c = cycle749()
        self.assertEqual(c.final.held_shares,0)
        self.assertEqual(c.final.pending_proceeds,0)
        self.assertEqual(c.settled_cash,c.timeline.config.initial_cash+c.final.sales[0].net_pnl)
        for changes in ({"timeline":None},{"book":None},
                        {"timeline":replace(c.timeline,events=c.timeline.events[:-1])}):
            with self.assertRaises(ValueError):
                replace(c,**changes)
