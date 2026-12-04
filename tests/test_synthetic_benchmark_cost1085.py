import unittest
from dataclasses import replace
from test_synthetic_benchmark_cost1084 import chain_costs1084
from swing_trading.synthetic_benchmark_cost1079 import venues1085


class VenueCosts1085Tests(unittest.TestCase):
    def test_disjoint_venue_cost_totals_and_immutable_scope(self):
        c = chain_costs1084()
        r = venues1085(c)
        self.assertEqual(tuple(x.venue for x in r),tuple(sorted({x.fill.venue for y in c.cycles for x in y.rows})))
        self.assertEqual(sum(x.totals.total_cost for x in r),c.totals.total_cost)
        self.assertEqual(sum(x.totals.net_pnl for x in r),c.totals.net_pnl)
        with self.assertRaisesRegex(ValueError,"EXACT_VENUE_NET_PNL"):
            venues1085(replace(c,totals=replace(c.totals,net_pnl=c.totals.net_pnl+1)))
        with self.assertRaisesRegex(ValueError,"EXACT_VENUE_COST"):
            venues1085(replace(c,totals=replace(c.totals,total_cost=c.totals.total_cost+1)))
