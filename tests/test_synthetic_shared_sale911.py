from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_shared_sale909 import SaleStudy911
from swing_trading.synthetic_shared_sessions889 import replay895
from swing_trading.vn_backtest_execution_fixture import VNAction
from test_synthetic_shared_sessions892 import study892
from test_synthetic_shared_sale909 import buys909
from test_synthetic_shared_sale910 import releases910


def sells911():
    s = study892()
    delta = timedelta(days=3)
    pools = []
    for p in s.orders.calendar.pools:
        e = p.evidence
        session = replace(e.session,session_index=e.session.session_index+3,
                          opened_utc=e.session.opened_utc+delta,closed_utc=e.session.closed_utc+delta)
        terms = replace(e.terms,effective_from=e.terms.effective_from+delta,
                        effective_until=e.terms.effective_until+delta)
        quotes = tuple(replace(q,observation_id="sell-"+q.observation_id,action=VNAction.EXIT_LONG_SELL,
                               session_index=session.session_index,event_utc=q.event_utc+delta,
                               known_utc=q.known_utc+delta,price=terms.upper) for q in e.observations)
        pools.append(replace(p,side=VNAction.EXIT_LONG_SELL,cutoff=session.closed_utc,
                            evidence=replace(e,session=session,terms=terms,observations=quotes,
                                             observed_through=session.closed_utc)))
    contenders = tuple(replace(c,order=replace(c.order,order_id="sell-"+c.order.order_id,
                        alert_id="sell-"+c.order.alert_id,action=VNAction.EXIT_LONG_SELL,
                        alert_utc=c.order.alert_utc+delta,submitted_utc=c.order.submitted_utc+delta,
                        expires_utc=c.order.expires_utc+delta)) for c in s.orders.contenders)
    return replay895(replace(s,orders=replace(s.orders,contenders=contenders,
                         calendar=replace(s.orders.calendar,pools=tuple(pools),cutoff=pools[-1].cutoff))))


def sale911():
    return SaleStudy911(buys909(),sells911(),tuple(sorted(releases910(),key=lambda x:x.key)))


class Study911Tests(unittest.TestCase):
    def test_exact_scope_and_release_inventory(self):
        s = sale911()
        with self.assertRaises(ValueError):
            replace(s,sells=s.buys.budget.replay)
        with self.assertRaises(ValueError):
            replace(s,releases=(s.releases[0],s.releases[0]))
        self.assertEqual(replace(s,releases=()).releases,())
