import unittest
from dataclasses import fields,is_dataclass,replace
from datetime import datetime,timedelta
from fractions import Fraction
from test_synthetic_multi_cash979 import multi_cash979
from swing_trading.synthetic_multi_budget969 import MultiBudget969,trace976
from swing_trading.synthetic_shared_budget899 import trace906
from swing_trading.synthetic_shared_sessions889 import replay895
from swing_trading.synthetic_settled919 import replay925
from swing_trading.synthetic_multi_cash979 import MultiCash979
from swing_trading.synthetic_multi_cycles1029 import Closed1029,Chain1032,next_config1030


def shift_fixture1032(obj,delta):
    if isinstance(obj,datetime):
        return obj+delta
    if isinstance(obj,tuple):
        return tuple(shift_fixture1032(x,delta) for x in obj)
    if is_dataclass(obj):
        changes = {}
        for f in fields(obj):
            val = getattr(obj,f.name)
            if f.name in ("order_id","alert_id","observation_id","calendar_revision","revision"):
                val = "next-"+val
            elif f.name=="key":
                val = tuple("next-"+x for x in val)
            elif f.name in ("session_index","release_session","received_session"):
                val += 20
            else:
                val = shift_fixture1032(val,delta)
            changes[f.name]=val
        return replace(obj,**changes)
    return obj


def chain1032():
    a = Closed1029(multi_cash979())
    p = a.plan
    at = p.cutoff+timedelta(days=1)
    cfg = next_config1030(a,at,risk_limit=Fraction(2000),max_instruments=2)
    delta = at-p.buys.plan.config.frozen_utc
    budgets = tuple(replace(b,config=cfg,risks=shift_fixture1032(b.risks,delta),
        replay=replay895(shift_fixture1032(b.replay.study,delta))) for b in p.buys.plan.books)
    buy = trace976(MultiBudget969(cfg,p.buys.plan.cutoff+delta,budgets))
    books = tuple(replace(b,cutoff=b.cutoff+delta,receipts=shift_fixture1032(b.receipts,delta),
        replay=replay925(replace(b.replay.plan,buys=trace906(budget),
            sells=shift_fixture1032(b.replay.plan.sells,delta),
            releases=shift_fixture1032(b.replay.plan.releases,delta))))
        for b,budget in zip(p.books,budgets))
    b = Closed1029(MultiCash979(buy,books,p.cutoff+delta))
    return Chain1032((a,b))


class MultiChain1032Tests(unittest.TestCase):
    def test_two_real_fixture_cycles_reuse_only_settled_capital(self):
        c = chain1032()
        a,b = c.cycles
        self.assertEqual(b.plan.buys.plan.config.initial_cash,a.settled_cash)
        self.assertEqual(c.final_cash,b.settled_cash)
        for rows in ((),(a,a),(b,a)):
            with self.assertRaises(ValueError):
                Chain1032(rows)
