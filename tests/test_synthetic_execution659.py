from datetime import datetime, timezone
from decimal import Decimal
import unittest

from swing_trading.contracts import Strategy
from swing_trading.synthetic_execution659 import SimulationPlan659

T = datetime(2026, 1, 1, tzinfo=timezone.utc)
D = Decimal


class Strategy659Tests(unittest.TestCase):
    def test_separate_explicit_horizons_and_no_authority(self):
        for strategy, days in ((Strategy.SHORT, 3), (Strategy.SWING, 60)):
            p = SimulationPlan659(strategy, "fixture", T, days, D("100"))
            self.assertFalse(p.action_eligible)
        for strategy, days in ((Strategy.SHORT, 11), (Strategy.SWING, 9)):
            with self.assertRaises(ValueError):
                SimulationPlan659(strategy, "fixture", T, days, D("100"))
        for args in ((Strategy.SHORT, "", 3, D("100"), True),
                     (Strategy.SHORT, "r", True, D("100"), True),
                     (Strategy.SHORT, "r", 3, D("NaN"), True),
                     (Strategy.SHORT, "r", 3, D("100"), False)):
            with self.assertRaises(ValueError):
                SimulationPlan659(args[0], args[1], T, args[2], args[3], args[4])
