import unittest
from dataclasses import replace
from test_synthetic_multi_cash979 import multi_cash979
from swing_trading.synthetic_settled919 import replay925
from swing_trading.synthetic_multi_cash979 import validate980


class MultiSaleIds980Tests(unittest.TestCase):
    def test_sell_alert_alias_across_books_rejected(self):
        p = multi_cash979()
        validate980(p)
        a,b = p.books
        plan = b.replay.plan
        left = a.replay.plan.sells.orders.contenders[0].order.alert_id
        rows = plan.sells.orders.contenders
        changed = (replace(rows[0], order=replace(rows[0].order, alert_id=left)),) + rows[1:]
        altered = replace(plan, sells=replace(plan.sells, orders=replace(plan.sells.orders, contenders=changed)))
        with self.assertRaisesRegex(ValueError, "MST_980_REUSED_GLOBAL_ID"):
            validate980(replace(p, books=(a,replace(b,replay=replay925(altered)))))
