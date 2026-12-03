import unittest
from dataclasses import replace
from fractions import Fraction
from test_synthetic_shared_budget899 import budget899
from swing_trading.synthetic_shared_sessions889 import replay895
from swing_trading.synthetic_multi_budget969 import MultiBudget969


def renamed969(book, symbol, *, rename_orders=True, rename_alerts=True, rename_quotes=True):
    study = book.replay.study
    pools = tuple(replace(p, instrument=symbol, evidence=replace(p.evidence,
        observations=tuple(replace(q, instrument_id=symbol,
            observation_id=symbol + "-" + q.observation_id if rename_quotes else q.observation_id)
            for q in p.evidence.observations))) for p in study.orders.calendar.pools)
    contenders = tuple(replace(c, order=replace(c.order, instrument_id=symbol,
        order_id=symbol + "-" + c.order.order_id if rename_orders else c.order.order_id,
        alert_id=symbol + "-" + c.order.alert_id if rename_alerts else c.order.alert_id))
        for c in study.orders.contenders)
    orders = replace(study.orders, calendar=replace(study.orders.calendar, pools=pools), contenders=contenders)
    risks = tuple(replace(r, order=c.order) for r, c in zip(book.risks, contenders))
    return replace(book, replay=replay895(replace(study, orders=orders)), risks=risks)


def multi969(**changes):
    a = budget899()
    config = replace(a.config, initial_cash=Fraction(20000), risk_limit=Fraction(2000))
    config = replace(config, **changes)
    a = replace(a, config=config)
    b = renamed969(a, "ZZZ")
    return MultiBudget969(config, a.replay.study.orders.calendar.cutoff, (a, b))


class MultiBudget969Tests(unittest.TestCase):
    def test_exact_single_config_and_unique_books(self):
        p = multi969()
        self.assertEqual(len(p.books), 2)
        for books in ((), (p.books[0], p.books[0]), tuple(reversed(p.books)),
                      (p.books[0], replace(p.books[1], config=replace(p.config, initial_cash=Fraction(30000))))):
            with self.assertRaises(ValueError):
                replace(p, books=books)
