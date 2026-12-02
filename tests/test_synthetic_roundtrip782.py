from dataclasses import replace
import unittest
from swing_trading.synthetic_roundtrip779 import mark_revisions782
from test_synthetic_roundtrip781 import marks781


class Revisions782Tests(unittest.TestCase):
    def test_revision_identity_immutable(self):
        e = marks781()
        self.assertEqual(mark_revisions782(e),mark_revisions782(e))
        i,j = next((i,j) for i,a in enumerate(e.observations) for j,b in enumerate(e.observations)
                   if i<j and a.marks and b.marks and a.marks[0].instrument_id==b.marks[0].instrument_id
                   and a.marks[0].venue==b.marks[0].venue and a.marks[0].event_utc!=b.marks[0].event_utc)
        obs = e.observations[j]
        bad = replace(obs,marks=(replace(obs.marks[0],revision=e.observations[i].marks[0].revision),*obs.marks[1:]))
        with self.assertRaises(ValueError):
            mark_revisions782(replace(e,observations=e.observations[:j]+(bad,)+e.observations[j+1:]))
