from dataclasses import replace
import unittest
from swing_trading.synthetic_concurrent759 import ConcurrentBuy759,validate_inventory761
from swing_trading.synthetic_multisession729 import multi_session735
from test_synthetic_concurrent760 import plan760


class Inventory761Tests(unittest.TestCase):
    def test_unique_identities_and_noncompeting_instruments(self):
        p = plan760()
        validate_inventory761(p)
        a,b = p.buys
        with self.assertRaises(ValueError):
            validate_inventory761(replace(p,buys=(a,a)))
        o = replace(b.risk.order,instrument_id=a.risk.order.instrument_id)
        r = replace(b.risk,order=o)
        s = replace(b.result.schedule,order=o,sessions=())
        with self.assertRaises(ValueError):
            validate_inventory761(replace(p,buys=(a,ConcurrentBuy759(r,multi_session735(s)))))
        s = replace(b.result.schedule,sessions=a.result.schedule.sessions)
        with self.assertRaises(ValueError):
            validate_inventory761(replace(p,buys=(a,ConcurrentBuy759(b.risk,multi_session735(s)))))
        with self.assertRaises(ValueError):
            validate_inventory761(None)
