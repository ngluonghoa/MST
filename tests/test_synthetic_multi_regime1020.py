import unittest
from dataclasses import replace
from datetime import timedelta
from test_synthetic_execution659 import T
from test_synthetic_multi_regime1019 import protocol1019
from swing_trading.synthetic_multi_regime1019 import Observation1020,Regime1019


def observation1020():
    return Observation1020(protocol1019().revision,"regime-a",T,T+timedelta(days=1),T,Regime1019.BULL)


class RegimeObservation1020Tests(unittest.TestCase):
    def test_no_retroactive_classification_or_invented_unknown_label(self):
        o = observation1020()
        for change in ({"known_utc":T+timedelta(seconds=1)},{"end":T},
                       {"regime":Regime1019.UNKNOWN},{"evidence_id":""}):
            with self.assertRaises(ValueError):
                replace(o,**change)
