import unittest
from dataclasses import replace
from datetime import timedelta
from test_synthetic_multi_cash979 import multi_cash979
from test_synthetic_multi_regime1019 import protocol1019
from test_synthetic_multi_regime1020 import observation1020
from swing_trading.synthetic_multi_regime1019 import Study1021,Regime1019


def study1021():
    a = observation1020()
    b = replace(a,evidence_id="regime-b",start=a.end,end=a.end+timedelta(days=1),
                known_utc=a.end,regime=Regime1019.BEAR)
    return Study1021(multi_cash979(),protocol1019(),(a,b))


class RegimeStudy1021Tests(unittest.TestCase):
    def test_exact_frozen_protocol_nonoverlap_and_gaps_allowed(self):
        s = study1021()
        a,b = s.observations
        self.assertEqual(replace(s,observations=()).observations,())
        for rows in ((b,a),(a,a),(a,replace(b,start=a.start,known_utc=a.start)),
                     (replace(a,protocol_revision="foreign"),b)):
            with self.assertRaises(ValueError):
                replace(s,observations=rows)
        with self.assertRaises(ValueError):
            replace(s,protocol=replace(s.protocol,frozen_utc=s.protocol.frozen_utc+timedelta(seconds=1)))
