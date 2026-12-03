import unittest
from dataclasses import replace
from test_synthetic_multi_budget969 import multi969
from test_synthetic_constrained_cash930 import cash930
from swing_trading.synthetic_multi_budget969 import trace976
from swing_trading.synthetic_shared_budget899 import trace906
from swing_trading.synthetic_shared_sale909 import lots909
from swing_trading.synthetic_settled919 import replay925
from swing_trading.synthetic_constrained_cash929 import CashEvidence930, sales929
from swing_trading.synthetic_multi_cash979 import MultiCash979


def cash_book979(budget, *, receive=True):
    original = cash930()
    p = original.replay.plan
    buy = trace906(budget)
    symbol = budget.risks[0].order.instrument_id
    prefix = "" if symbol == "SYNTH" else symbol + "-"
    orders = p.sells.orders
    pools = tuple(replace(pool, instrument=symbol, evidence=replace(pool.evidence,
        observations=tuple(replace(q, instrument_id=symbol, observation_id=prefix+q.observation_id)
            for q in pool.evidence.observations))) for pool in orders.calendar.pools)
    contenders = tuple(replace(c, order=replace(c.order, instrument_id=symbol,
        order_id=prefix+c.order.order_id, alert_id=prefix+c.order.alert_id)) for c in orders.contenders)
    sells = replace(p.sells, orders=replace(orders, contenders=contenders,
        calendar=replace(orders.calendar, pools=pools)))
    releases = tuple(sorted((replace(x, key=lot.key)
        for x, lot in zip(p.releases, lots909(buy))), key=lambda x:x.key))
    replay = replay925(replace(p, buys=buy, sells=sells, releases=releases))
    templates = {x.key:x for x in original.receipts}
    receipts = tuple(sorted((replace(templates[(sale.fill.order_id[len(prefix):],
        sale.fill.observation_id[len(prefix):])], key=(sale.fill.order_id,sale.fill.observation_id),
        proceeds=sale.proceeds) for sale in sales929(replay)),key=lambda x:x.key)) if receive else ()
    return CashEvidence930(replay, receipts, original.cutoff)


def multi_cash979(*, receive=True):
    buy = trace976(multi969())
    books = tuple(cash_book979(b, receive=receive) for b in buy.plan.books)
    return MultiCash979(buy, books, books[0].cutoff)


class MultiCash979Tests(unittest.TestCase):
    def test_exact_book_binding_and_cutoff(self):
        p = multi_cash979()
        self.assertEqual(len(p.books), 2)
        for books in ((), p.books[:1], tuple(reversed(p.books))):
            with self.assertRaises(ValueError):
                replace(p, books=books)
