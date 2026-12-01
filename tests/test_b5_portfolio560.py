"""§560 fictional B5 same-size budget, not account authority."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D, localcontext
import json
import unittest

from swing_trading.b5_portfolio560 import B5PortfolioPlan560
from swing_trading.b8_portfolio429 import B8PortfolioPlan429
from swing_trading.contracts import Strategy
from swing_trading.range_baseline_preview385 import RangeState385
from test_b5_liquidity559 import fixture559
from test_b5_support552 import rf552
from swing_trading.engine import evaluate_baseline_preview
from test_baseline_engine375 import request, row


def fixture560(strategy=Strategy.SHORT, *, failed=False, **kw):
    inputs,p=fixture559(strategy,failed=failed)
    session=p.prior.prior
    target=inputs.snapshots_for(session.prior.prior.prior.timeframe)[session.target_index].selected
    budget=B8PortfolioPlan429(target.market_bar_key.instrument_id,strategy,
        target.verified_at_utc,60,"fictional-currency",D(1),D(100000),
        D(10000),D(0),D(".1"),D(".2"))
    return inputs,B5PortfolioPlan560(p,replace(budget,**kw))


class B5Portfolio560Tests(unittest.TestCase):
    def test_both_strategies_exact_cost_and_redaction(self):
        for failed,variant in ((False,"B5/E_RECLAIM"),(True,"B5/E_FAILED_BREAK")):
            for strategy in Strategy:
                inputs,p=fixture560(strategy,failed=failed)
                r,s=rf552(inputs,p,variant,strategy)
                self.assertIs(r.state,RangeState385.MATCH,r.reason)
                risk=r.private_prior.private_prior.private_prior.private_risk
                with localcontext() as ctx:
                    ctx.prec=50
                    self.assertEqual(r.private_portfolio.cash_required,D(24)*10*risk.private_entry_factor)
                    self.assertEqual(r.private_portfolio.added_risk,risk.private_net_risk*10)
                self.assertEqual(r.private_portfolio.cash_required,D(240))
                self.assertFalse(s["phases"][-1]["action_eligible"])
                self.assertNotIn("private_portfolio",json.dumps(s))

    def test_exact_cash_and_independent_limits(self):
        for kw,state in ((dict(available_cash=D(240)),RangeState385.MATCH),
                         (dict(available_cash=D("239.99")),RangeState385.NONMATCH),
                         (dict(candidate_trade_risk_fraction=D(".000001")),RangeState385.NONMATCH),
                         (dict(reserved_risk=D(20000)),RangeState385.NONMATCH)):
            inputs,p=fixture560(**kw)
            self.assertIs(rf552(inputs,p)[0].state,state)

    def test_scope_and_freshness(self):
        inputs,p=fixture560()
        q=p.portfolio
        for kw in (dict(instrument_id="wrong"),dict(strategy=Strategy.SWING),
                   dict(known_at_utc=q.known_at_utc+timedelta(seconds=1)),
                   dict(known_at_utc=q.known_at_utc-timedelta(seconds=61))):
            self.assertIs(rf552(inputs,replace(p,portfolio=replace(q,**kw)))[0].state,RangeState385.BLOCKED)

    def test_predecessor_liquidity(self):
        inputs,p=fixture560()
        for kw,state in ((dict(order_shares=11),RangeState385.NONMATCH),
                         (dict(candidate_min_mean_turnover=None),RangeState385.DISTANCE)):
            q=replace(p,prior=replace(p.prior,liquidity=replace(p.prior.liquidity,**kw)))
            r=rf552(inputs,q)[0]
            self.assertIs(r.state,state)
            self.assertIsNone(r.private_portfolio)

    def test_invalid_config(self):
        inputs,p=fixture560()
        for q in (replace(p,prior=p.prior.prior),replace(p,portfolio=replace(p.portfolio,equity=D(0))),
                  replace(p,portfolio=replace(p.portfolio,currency_policy=""))):
            result=evaluate_baseline_preview(inputs,requests=(request("B5",q,strategy=Strategy.SHORT,variant="B5/E_RECLAIM"),))
            self.assertIsNone(row(result,"B5",Strategy.SHORT).private_preview)
            s=next(x for x in result.safe_phase_summary()["zones"]
                   if x["zone_id"]=="B5" and x["strategy"]==Strategy.SHORT.value)
            self.assertTrue(all(v["ingredient_state"]=="CONFIG_REJECTED" for v in s["phases"]))

    def test_reject_inconsistent_typed_predecessor_evidence(self):
        from swing_trading.b5_portfolio560 import _portfolio560
        data,p=fixture560()
        result,_=rf552(data,p)
        self.assertIs(result.state,RangeState385.MATCH)
        liquid=result.private_prior
        settled=liquid.private_prior
        session=settled.private_prior
        for bad in (replace(liquid,private_prior=None),
                    replace(liquid,private_liquidity=None),
                    replace(liquid,private_prior=replace(settled,state=RangeState385.BLOCKED)),
                    replace(liquid,private_liquidity=replace(liquid.private_liquidity,candidate_match=False)),
                    replace(liquid,private_prior=replace(settled,private_prior=None)),
                    replace(liquid,private_prior=replace(settled,private_prior=replace(session,state=RangeState385.BLOCKED)))):
            with self.assertRaises(ValueError):
                _portfolio560(p,bad,Strategy.SHORT)
        for bad_session in (replace(session,private_risk=None),replace(session,private_candidate=None)):
            with self.assertRaises(ValueError):
                _portfolio560(p,replace(liquid,private_prior=replace(settled,private_prior=bad_session)),Strategy.SHORT)

    def test_fail_closed_for_incomplete_later_risk(self):
        from swing_trading.b5_portfolio560 import _portfolio560
        data,p=fixture560()
        result,_=rf552(data,p)
        liquid=result.private_prior
        settled=liquid.private_prior
        session=settled.private_prior
        risk=session.private_risk
        for bad_risk in (replace(risk,state=RangeState385.BLOCKED),
                         replace(risk,private_reference=risk.private_reference+D(1)),
                         replace(risk,private_entry_factor=None)):
            bad=replace(liquid,private_prior=replace(settled,private_prior=replace(session,private_risk=bad_risk)))
            proof=_portfolio560(p,bad,Strategy.SHORT)
            self.assertIs(proof.state,RangeState385.BLOCKED)
            self.assertIsNone(proof.private_portfolio)
        incomplete=replace(session,private_risk=replace(risk,private_net_risk=None))
        proof=_portfolio560(p,replace(liquid,private_prior=replace(settled,private_prior=incomplete)),Strategy.SHORT)
        self.assertIs(proof.state,RangeState385.MISSING)
        self.assertFalse(proof.private_portfolio.action_eligible)
