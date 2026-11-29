"""§525 fictional B2 budget at later raw candidate, no order authority."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D, localcontext
import json
import unittest

from swing_trading.b2_portfolio525 import B2PortfolioPlan525
from swing_trading.b8_portfolio429 import B8PortfolioPlan429
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.s1_context_preview439 import S1State439
from test_b2_context516 import run
from test_b2_liquidity524 import model524


def model525(tf=Timeframe.M15, strategy=Strategy.SHORT, **kw):
    inputs, p = model524(tf, strategy)
    target = inputs.snapshots_for(tf)[p.prior.prior.target_index].selected
    budget = B8PortfolioPlan429(target.market_bar_key.instrument_id, strategy,
        target.verified_at_utc, 60, "fictional-currency", D(1), D(100000),
        D(10000), D(0), D(".1"), D(".2"))
    return inputs, B2PortfolioPlan525(p, replace(budget, **kw))


class B2Portfolio525Tests(unittest.TestCase):
    def test_both_frames_strategy_exact_later_cost_and_redaction(self):
        for tf in (Timeframe.M15, Timeframe.H1):
            for strategy in Strategy:
                inputs, p = model525(tf, strategy)
                row, safe = run(inputs, p, strategy)
                r = row.private_preview.assessments[-1][1]
                self.assertIs(r.state, S1State439.MATCH)
                risk = r.private_prior.private_prior.private_prior.private_risk
                with localcontext() as ctx:
                    ctx.prec = 50
                    self.assertEqual(r.private_portfolio.cash_required, D(17)*D(10)*risk.private_entry_factor)
                    self.assertEqual(r.private_portfolio.added_risk, risk.private_net_risk*10)
                self.assertEqual(r.private_portfolio.cash_required, D("170.51034"))
                self.assertFalse(row.private_preview.action_eligible)
                self.assertNotIn("private_portfolio", json.dumps(safe))
                self.assertNotIn("fictional-currency", json.dumps(safe))

    def test_exact_cash_boundary_and_independent_limits(self):
        for kw, expected in ((dict(available_cash=D("170.51034")), S1State439.MATCH),
                             (dict(available_cash=D("170.51033")), S1State439.NONMATCH),
                             (dict(candidate_trade_risk_fraction=D(".000001")), S1State439.NONMATCH),
                             (dict(reserved_risk=D(20000)), S1State439.NONMATCH)):
            inputs, p = model525(**kw)
            self.assertIs(run(inputs, p)[0].private_preview.assessments[-1][1].state, expected)

    def test_scope_and_freshness(self):
        inputs, p = model525()
        q = p.portfolio
        for changes in (dict(instrument_id="wrong"), dict(strategy=Strategy.SWING),
                        dict(known_at_utc=q.known_at_utc+timedelta(seconds=1)),
                        dict(known_at_utc=q.known_at_utc-timedelta(seconds=61))):
            bad = replace(p, portfolio=replace(q, **changes))
            self.assertIs(run(inputs, bad)[0].private_preview.assessments[-1][1].state, S1State439.BLOCKED)

    def test_predecessor_liquidity_not_bypassed(self):
        inputs, p = model525()
        for changes, state in ((dict(order_shares=11), S1State439.NONMATCH),
                               (dict(candidate_min_mean_turnover=None), S1State439.DISTANCE)):
            bad = replace(p, prior=replace(p.prior, liquidity=replace(p.prior.liquidity, **changes)))
            r = run(inputs, bad)[0].private_preview.assessments[-1][1]
            self.assertIs(r.state, state)
            self.assertIsNone(r.private_portfolio)

    def test_invalid_explicit_budget_or_prior(self):
        inputs, p = model525()
        for bad in (replace(p, prior=p.prior.prior),
                    replace(p, portfolio=replace(p.portfolio, equity=D(0))),
                    replace(p, portfolio=replace(p.portfolio, currency_policy=""))):
            self.assertIsNone(run(inputs, bad)[0].private_preview)
