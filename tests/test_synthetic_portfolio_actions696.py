from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_portfolio_actions689 import marked_value696, ActionState693
from swing_trading.synthetic_portfolio_sales679 import initial_liquidation685, apply_sale686
from test_synthetic_portfolio_actions693 import action_state693, state693
from test_synthetic_portfolio_actions695 import mark695
from test_synthetic_portfolio_sales682 import sale682


class MarkValue696Tests(unittest.TestCase):
    def test_complete_fresh_post_action_inventory(self):
        s = action_state693()
        m = mark695()
        self.assertEqual(marked_value696(s,(m,),s.as_of,0),200*m.price*s.holdings[0].unit_multiplier)
        for marks in ((),(m,m),(None,),[m],(replace(m,instrument_id="other"),),
                      (replace(m,event_utc=s.as_of-timedelta(days=2)),)):
            with self.assertRaises(ValueError):
                marked_value696(s,marks,s.as_of,31622400)
        for cutoff,limit in ((s.as_of-timedelta(seconds=1),10),(s.as_of+timedelta(seconds=1),0),(s.as_of,-1)):
            with self.assertRaises(ValueError):
                marked_value696(s,(m,),cutoff,limit)
        with self.assertRaises(ValueError):
            marked_value696(None,(),s.as_of,0)
        flat = ActionState693(apply_sale686(state693().base,sale682()))
        self.assertEqual(marked_value696(flat,(),flat.as_of,0),0)
