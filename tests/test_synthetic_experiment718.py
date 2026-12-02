from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_experiment709 import ReconciledBook713, BootstrapPolicy716, experiment_report718
from swing_trading.synthetic_portfolio_actions689 import ActionState693, DividendState694, EquityPoint697
from test_synthetic_experiment712 import extra_sell712
from test_synthetic_portfolio_actions697 import point697


class Experiment718Tests(unittest.TestCase):
    def test_exact_frozen_scope_and_deterministic_integrated_report(self):
        book = ReconciledBook713(extra_sell712())
        base = book.book.submissions.scope.state
        p = EquityPoint697(DividendState694(ActionState693(base)),(),base.as_of,0)
        policy = BootstrapPolicy716(42,200,False)
        points = (p,replace(p,cutoff=p.cutoff+timedelta(seconds=1)))
        a = experiment_report718(book,policy,points)
        self.assertEqual(a,experiment_report718(book,policy,points))
        self.assertEqual(a.lifecycle.rates.tracked_orders,3)
        self.assertEqual(a.quality.closed_count,1)
        self.assertEqual(a.post_liquidation_drawdown.max_drawdown,0)
        self.assertFalse(a.validated_backtest)
        self.assertEqual(a.decision,"NO_TRADE")
        self.assertNotEqual(a.digest,experiment_report718(book,replace(policy,seed=43),points).digest)
        with self.assertRaises(ValueError):
            experiment_report718(book,policy,(point697(),))
        with self.assertRaises(ValueError):
            experiment_report718(book,policy,())
