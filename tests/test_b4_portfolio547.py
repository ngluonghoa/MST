"""§547 fictional B4 same-size budget, not account authority."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D, localcontext
import json
import unittest

from swing_trading.b4_portfolio547 import B4PortfolioPlan547
from swing_trading.b8_portfolio429 import B8PortfolioPlan429
from swing_trading.contracts import Strategy
from swing_trading.range_baseline_preview385 import RangeState385
from test_b4_liquidity546 import fixture546
from test_b4_risk542 import risk542
from test_b4_transition538 import evaluate


def fixture547(strategy=Strategy.SHORT, **kw):
    inputs,p=fixture546(strategy)
    session=p.prior.prior
    target=inputs.snapshots_for(session.prior.prior.prior.timeframe)[session.target_index].selected
    budget=B8PortfolioPlan429(target.market_bar_key.instrument_id,strategy,
        target.verified_at_utc,60,"fictional-currency",D(1),D(100000),
        D(10000),D(0),D(".1"),D(".2"))
    return inputs,B4PortfolioPlan547(p,replace(budget,**kw))


class B4Portfolio547Tests(unittest.TestCase):
    def test_both_strategies_exact_cost_and_redaction(self):
        for strategy in Strategy:
            inputs,p=fixture547(strategy)
            r,s=risk542(inputs,p,strategy)
            self.assertIs(r.state,RangeState385.MATCH,r.reason)
            risk=r.private_prior.private_prior.private_prior.private_risk
            with localcontext() as ctx:
                ctx.prec=50
                self.assertEqual(r.private_portfolio.cash_required,D(27)*10*risk.private_entry_factor)
                self.assertEqual(r.private_portfolio.added_risk,risk.private_net_risk*10)
            self.assertEqual(r.private_portfolio.cash_required,D(270))
            self.assertFalse(s["phases"][-1]["action_eligible"])
            self.assertNotIn("private_portfolio",json.dumps(s))

    def test_exact_cash_and_independent_limits(self):
        for kw,state in ((dict(available_cash=D(270)),RangeState385.MATCH),
                         (dict(available_cash=D("269.99")),RangeState385.NONMATCH),
                         (dict(candidate_trade_risk_fraction=D(".000001")),RangeState385.NONMATCH),
                         (dict(reserved_risk=D(20000)),RangeState385.NONMATCH)):
            inputs,p=fixture547(**kw)
            self.assertIs(risk542(inputs,p)[0].state,state)

    def test_scope_and_freshness(self):
        inputs,p=fixture547()
        q=p.portfolio
        for kw in (dict(instrument_id="wrong"),dict(strategy=Strategy.SWING),
                   dict(known_at_utc=q.known_at_utc+timedelta(seconds=1)),
                   dict(known_at_utc=q.known_at_utc-timedelta(seconds=61))):
            self.assertIs(risk542(inputs,replace(p,portfolio=replace(q,**kw)))[0].state,RangeState385.BLOCKED)

    def test_predecessor_liquidity(self):
        inputs,p=fixture547()
        for kw,state in ((dict(order_shares=11),RangeState385.NONMATCH),
                         (dict(candidate_min_mean_turnover=None),RangeState385.DISTANCE)):
            q=replace(p,prior=replace(p.prior,liquidity=replace(p.prior.liquidity,**kw)))
            r=risk542(inputs,q)[0]
            self.assertIs(r.state,state)
            self.assertIsNone(r.private_portfolio)

    def test_invalid_config(self):
        inputs,p=fixture547()
        for q in (replace(p,prior=p.prior.prior),replace(p,portfolio=replace(p.portfolio,equity=D(0))),
                  replace(p,portfolio=replace(p.portfolio,currency_policy=""))):
            _,s=evaluate(inputs,q)
            self.assertTrue(all(v["ingredient_state"]=="CONFIG_REJECTED" for v in s["phases"]))
