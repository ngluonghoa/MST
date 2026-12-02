from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.detector_phase_validation649 import PhaseConversionStats655,SyntheticPhase649,conversion_stats655,phase_inventory651
from test_detector_phase651 import phase_plan651
from test_detector_phase652 import confirmed652

class PhaseStats655Tests(unittest.TestCase):
    def test_warning_phases_separate_and_missing_not_negative(self):
        p,o,w=phase_plan651()
        c=confirmed652(o)
        other=replace(o,setup=replace(o.setup,setup_id="fixture-other"),event_id="candidate-B")
        inventory=phase_inventory651(p,(o,c,other),windows=(w,))
        self.assertEqual(conversion_stats655(inventory,SyntheticPhase649.CANDIDATE),PhaseConversionStats655(1,0,1,0,0,0,Fraction(1,2)))
        self.assertEqual(conversion_stats655(inventory,SyntheticPhase649.EARLY),PhaseConversionStats655(0,0,0,0,0,2,None))
        missing=phase_inventory651(p,(o,c),windows=())
        self.assertEqual(conversion_stats655(missing,SyntheticPhase649.CANDIDATE),PhaseConversionStats655(0,0,0,0,1,0,None))
