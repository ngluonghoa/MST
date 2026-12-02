from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_concurrent_sell769 import ConcurrentSellPlan769
from swing_trading.synthetic_concurrent759 import concurrent_result765
from swing_trading.synthetic_multisell739 import SellSchedule739,ReleaseInventory740,multi_sell746
from swing_trading.synthetic_portfolio_sales679 import initial_liquidation685,ShareRelease679
from swing_trading.vn_backtest_execution_fixture import VNAction
from test_synthetic_concurrent760 import plan760
from test_synthetic_execution659 import D


def sell_plan769():
    bought = concurrent_result765(plan760())
    initial = initial_liquidation685(bought.final)
    t = initial.as_of
    end = t+timedelta(hours=6)
    results = []
    for b in bought.plan.buys:
        o = b.risk.order
        order = replace(o,order_id="exit-"+o.order_id,alert_id="exit-"+o.alert_id,
                        action=VNAction.EXIT_LONG_SELL,submitted_utc=t)
        e = b.result.schedule.sessions[-1]
        q = replace(e.observations[0],observation_id="sell-"+o.order_id+"-1",
                    action=VNAction.EXIT_LONG_SELL,price=D("10"))
        first = replace(e,observations=(q,),observed_through=e.session.closed_utc)
        session = replace(e.session,session_index=e.session.session_index+1,
                          opened_utc=end,closed_utc=end+timedelta(hours=4))
        q2 = replace(q,observation_id="sell-"+o.order_id+"-2",
                     session_index=session.session_index,event_utc=end,known_utc=end)
        second = replace(e,session=session,observations=(q2,),observed_through=end)
        schedule = SellSchedule739(initial,order,end,b.result.schedule.calendar_revision,(first,second),True)
        lots = tuple(l for l in initial.base.lots if l.proof.fill.instrument_id==o.instrument_id)
        releases = tuple(ShareRelease679(l,"release",2,t) for l in lots)
        results.append(multi_sell746(ReleaseInventory740(schedule,releases)))
    return bought,ConcurrentSellPlan769(initial,end,tuple(results))


class Plan769Tests(unittest.TestCase):
    def test_common_frozen_initial_and_cutoff(self):
        _,p = sell_plan769()
        self.assertEqual(len(p.results),2)
        self.assertEqual(sum(r.order_state.filled for r in p.results),400)
        for changes in ({"initial":None},{"results":[p.results[0]]},{"results":(None,)},
                        {"cutoff":p.cutoff+timedelta(seconds=1)}):
            with self.assertRaises(ValueError):
                replace(p,**changes)
        self.assertEqual(replace(p,results=()).results,())
