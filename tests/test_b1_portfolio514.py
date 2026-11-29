"""§514 fictional same-size B1 budget, no account or trade authority."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D, localcontext
import json
import unittest

from swing_trading.b1_portfolio514 import B1PortfolioPlan514
from swing_trading.b8_portfolio429 import B8PortfolioPlan429
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.s1_context_preview439 import S1State439
from swing_trading.unified_mode459 import EngineMode
from test_b1_session511 import fixture
from test_b1_liquidity513 import bind as liquid
from test_b1_market506 import proof
from test_b1_major508 import MAJOR
from test_b1_decline499 import run


def bind(inputs, p, strategy=Strategy.SHORT, **kw):
    row = inputs.snapshots_for(Timeframe.D1)[p.prior.prior.target_index].selected
    budget = B8PortfolioPlan429(row.market_bar_key.instrument_id, strategy,
        row.verified_at_utc, 60, "fictional-currency", D(1), D(100000),
        D(10000), D(0), D(".1"), D(".2"))
    return inputs, B1PortfolioPlan514(p, replace(budget, **kw))


def model(early="B1/E_RECLAIM", major=False, strategy=Strategy.SHORT, **kw):
    return bind(*liquid(*fixture(early, major), strategy), strategy, **kw)


class B1Portfolio514Tests(unittest.TestCase):
    def test_variants_strategies_modes(self):
        for early in ("B1/E_RECLAIM", "B1/E_BOS_UP"):
            for major in (False, True):
                for strategy in Strategy:
                    inputs, p = model(early, major, strategy)
                    for mode in (EngineMode.RESEARCH, EngineMode.VALIDATION):
                        a, s = proof(inputs, p, MAJOR if major else early, strategy, mode)
                        r = a[-1][1]
                        self.assertIs(r.state, S1State439.MATCH)
                        self.assertEqual(r.private_portfolio.cash_required, D("210.210"))
                        session = r.private_prior.private_prior.private_prior
                        with localcontext() as ctx:
                            ctx.prec = 50
                            self.assertEqual(r.private_portfolio.added_risk,
                                             session.private_risk.private_net_risk * 10)
                        self.assertFalse(s["publication_allowed"])
                        self.assertNotIn("private_portfolio", json.dumps(s))
                        self.assertNotIn("fictional-currency", json.dumps(s))

    def test_cash_and_independent_risk_limits(self):
        for kw in (dict(available_cash=D(210)), dict(candidate_trade_risk_fraction=D(".000001")),
                   dict(reserved_risk=D(20000))):
            inputs, p = model(**kw)
            self.assertIs(proof(inputs, p)[0][-1][1].state, S1State439.NONMATCH)

    def test_exact_cash_boundary(self):
        inputs, p = model(available_cash=D("210.210"))
        self.assertIs(proof(inputs, p)[0][-1][1].state, S1State439.MATCH)

    def test_scope_and_clock(self):
        inputs, p = model()
        q = p.portfolio
        for changes in (dict(instrument_id="wrong"), dict(strategy=Strategy.SWING),
                        dict(known_at_utc=q.known_at_utc+timedelta(seconds=1)),
                        dict(known_at_utc=q.known_at_utc-timedelta(seconds=61))):
            self.assertIs(proof(inputs, replace(p, portfolio=replace(q, **changes)))[0][-1][1].state,
                          S1State439.BLOCKED)

    def test_invalid_terms_and_exact_prior(self):
        inputs, p = model()
        for q in (replace(p, portfolio=replace(p.portfolio, equity=D(0))),
                  replace(p, portfolio=replace(p.portfolio, currency_policy="")),
                  replace(p, prior=p.prior.prior)):
            row, _ = run(inputs, q)
            self.assertIsNone(row.private_preview)

    def test_prior_liquidity_nonmatch_not_bypassed(self):
        inputs, p = model()
        p = replace(p, prior=replace(p.prior, liquidity=replace(p.prior.liquidity, order_shares=10000)))
        result = proof(inputs, p)[0][-1][1]
        self.assertIs(result.state, S1State439.NONMATCH)
        self.assertFalse(hasattr(result, "private_portfolio"))
