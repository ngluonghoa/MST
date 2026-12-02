from dataclasses import replace
import unittest
from swing_trading.detector_phase_validation649 import phase_geometry657
from test_cross_zone_replay630 import fixture630,run630

class Geometry657Tests(unittest.TestCase):
    def test_geometry_is_not_a_confirmed_phase_and_blocked_slot_not_negative(self):
        d,p,rows,keys=fixture630()
        seq=run630(d,p,rows,keys)
        a=phase_geometry657(seq)
        self.assertEqual(a["requested_slots"],2)
        self.assertGreater(a["geometry_counts"]["R_F"],0)
        self.assertIs(a["phase_promotion_allowed"],False)
        self.assertEqual(a["decision"],"NO_TRADE")
        f=replace(seq.private_frames[0],private_preview=None)
        b=phase_geometry657(replace(seq,private_frames=(f,seq.private_frames[1])))
        self.assertGreaterEqual(b["unavailable_slots"],1)
        with self.assertRaises(ValueError):
            phase_geometry657(replace(seq,private_frames=()))
