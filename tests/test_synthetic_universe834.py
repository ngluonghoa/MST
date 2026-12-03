from dataclasses import replace
import unittest
from swing_trading.synthetic_universe829 import Coverage834,CoverageWitness834,coverage834
from test_synthetic_universe831 import universe831
from test_synthetic_temporal809 import day


def witness834(i=0,state=Coverage834.COMPLETE,cutoff=1):
    return CoverageWitness834(universe831().instruments[i],day(cutoff),day(cutoff),state,"snapshot")


class Coverage834Tests(unittest.TestCase):
    def test_coverage_not_missing_zero_and_exact_cutoff(self):
        u = universe831()
        w = witness834()
        rows = coverage834(u,day(1),(w,witness834(1)))
        self.assertTrue(rows[0].eligible)
        self.assertFalse(rows[1].eligible)
        self.assertIsNone(rows[2].coverage)
        for state in (Coverage834.INCOMPLETE,Coverage834.NOT_REQUESTED):
            self.assertFalse(coverage834(u,day(1),(replace(w,state=state),))[0].eligible)
        for bad in ((w,w),(witness834(cutoff=2),),[w]):
            with self.assertRaises(ValueError):
                coverage834(u,day(1),bad)
        with self.assertRaises(ValueError):
            replace(w,known_at=day(2))
