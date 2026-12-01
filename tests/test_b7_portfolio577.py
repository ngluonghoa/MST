"""§577 B7 hypothetical same-size portfolio budget, no account authority."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D, localcontext
import json
import unittest

from swing_trading.b7_portfolio577 import B7PortfolioPlan577, inspect_b7_portfolio577_preview
from swing_trading.b8_portfolio429 import B8PortfolioPlan429
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b7_liquidity576 import fixture576
from test_b7_bound570 import rf570
from test_b7_support_preview409 import run


def fixture577(*,choch=False,tf=Timeframe.M15,strategy=Strategy.SHORT,**kw):
    data,p,v=fixture576(choch=choch,tf=tf,strategy=strategy)
    session=p.prior.prior
    target=data.snapshots_for(tf)[session.target_index].selected
    budget=B8PortfolioPlan429(target.market_bar_key.instrument_id,strategy,
        target.verified_at_utc,60,"fictional-currency",D(1),D(100000),
        D(10000),D(0),D(".1"),D(".2"))
    return data,B7PortfolioPlan577(p,replace(budget,**kw)),v


class B7Portfolio577Tests(unittest.TestCase):
    def test_both_variants_strategies_and_exact_size(self):
        for choch in (False,True):
            for strategy in Strategy:
                data,p,v=fixture577(choch=choch,strategy=strategy)
                r,s=rf570(data,p,v,strategy)
                self.assertIs(r.state,RangeState385.MATCH,r.reason)
                risk=r.private_prior.private_prior.private_prior.private_risk
                with localcontext() as ctx:
                    ctx.prec=50
                    self.assertEqual(r.private_portfolio.cash_required,D(14)*10*risk.private_entry_factor)
                    self.assertEqual(r.private_portfolio.added_risk,risk.private_net_risk*10)
                self.assertEqual(r.private_portfolio.cash_required,D(140))
                self.assertFalse(s["phases"][-1]["action_eligible"])
                self.assertNotIn("private_portfolio",json.dumps(s))

    def test_exact_cash_and_independent_limits(self):
        for kw,state in ((dict(available_cash=D(140)),RangeState385.MATCH),
                         (dict(available_cash=D("139.99")),RangeState385.NONMATCH),
                         (dict(candidate_trade_risk_fraction=D(".000001")),RangeState385.NONMATCH),
                         (dict(reserved_risk=D(20000)),RangeState385.NONMATCH)):
            data,p,v=fixture577(**kw)
            self.assertIs(rf570(data,p,v)[0].state,state)

    def test_scope_and_freshness(self):
        data,p,v=fixture577()
        q=p.portfolio
        for kw in (dict(instrument_id="wrong"),dict(strategy=Strategy.SWING),
                   dict(known_at_utc=q.known_at_utc+timedelta(seconds=1)),
                   dict(known_at_utc=q.known_at_utc-timedelta(seconds=61))):
            self.assertIs(rf570(data,replace(p,portfolio=replace(q,**kw)),v)[0].state,RangeState385.BLOCKED)

    def test_predecessor_liquidity(self):
        data,p,v=fixture577()
        for kw,state in ((dict(order_shares=11),RangeState385.NONMATCH),
                         (dict(candidate_min_mean_turnover=None),RangeState385.DISTANCE)):
            q=replace(p,prior=replace(p.prior,liquidity=replace(p.prior.liquidity,**kw)))
            r=rf570(data,q,v)[0]
            self.assertIs(r.state,state)
            self.assertIsNone(r.private_portfolio)

    def test_invalid_config(self):
        data,p,v=fixture577()
        for q in (replace(p,prior=None),replace(p,portfolio=replace(p.portfolio,equity=D(0))),
                  replace(p,portfolio=replace(p.portfolio,currency_policy=""))):
            with self.assertRaises(ValueError):
                inspect_b7_portfolio577_preview(data,strategy=Strategy.SHORT,variant_id=v,plan=q)
            row,safe=run(data,q,strategy=Strategy.SHORT,variant=v)
            self.assertIsNone(row.private_preview)
            self.assertTrue(all(x["ingredient_state"]=="CONFIG_REJECTED" for x in safe["phases"]))

    def test_reject_inconsistent_typed_predecessor_evidence(self):
        from swing_trading.b7_portfolio577 import _portfolio577
        data,p,v=fixture577()
        result,_=rf570(data,p,v)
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
                _portfolio577(p,bad,Strategy.SHORT)
        for bad_session in (replace(session,private_risk=None),replace(session,private_candidate=None)):
            with self.assertRaises(ValueError):
                _portfolio577(p,replace(liquid,private_prior=replace(settled,private_prior=bad_session)),Strategy.SHORT)

    def test_fail_closed_for_incomplete_later_risk(self):
        from swing_trading.b7_portfolio577 import _portfolio577
        data,p,v=fixture577()
        result,_=rf570(data,p,v)
        liquid=result.private_prior
        settled=liquid.private_prior
        session=settled.private_prior
        risk=session.private_risk
        for bad_risk in (replace(risk,state=RangeState385.BLOCKED),
                         replace(risk,private_reference=risk.private_reference+D(1)),
                         replace(risk,private_entry_factor=None)):
            bad=replace(liquid,private_prior=replace(settled,private_prior=replace(session,private_risk=bad_risk)))
            proof=_portfolio577(p,bad,Strategy.SHORT)
            self.assertIs(proof.state,RangeState385.BLOCKED)
            self.assertIsNone(proof.private_portfolio)
        incomplete=replace(session,private_risk=replace(risk,private_net_risk=None))
        proof=_portfolio577(p,replace(liquid,private_prior=replace(settled,private_prior=incomplete)),Strategy.SHORT)
        self.assertIs(proof.state,RangeState385.MISSING)
        self.assertFalse(proof.private_portfolio.action_eligible)
