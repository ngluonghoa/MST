from dataclasses import replace
import unittest
from swing_trading.synthetic_concurrent_sell769 import validate_sell_inventory770
from swing_trading.synthetic_multisell739 import multi_sell746
from test_synthetic_concurrent_sell769 import sell_plan769


class Inventory770Tests(unittest.TestCase):
    def test_distinct_instrument_and_liquidity_scope(self):
        _,p = sell_plan769()
        validate_sell_inventory770(p)
        a,b = p.results
        with self.assertRaises(ValueError):
            validate_sell_inventory770(replace(p,results=(a,a)))
        s = b.inventory.schedule
        sessions = list(s.sessions)
        q = replace(sessions[0].observations[0],observation_id=a.inventory.schedule.sessions[0].observations[0].observation_id)
        sessions[0] = replace(sessions[0],observations=(q,))
        other = multi_sell746(replace(b.inventory,schedule=replace(s,sessions=tuple(sessions))))
        with self.assertRaises(ValueError):
            validate_sell_inventory770(replace(p,results=(a,other)))
        with self.assertRaises(ValueError):
            validate_sell_inventory770(None)
