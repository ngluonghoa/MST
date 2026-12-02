from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_multisession729 import replay_steps733
from test_synthetic_execution659 import T
from test_synthetic_multisession730 import schedule730


class Replay733Tests(unittest.TestCase):
    def test_partial_across_sessions_and_cutoff(self):
        s = schedule730()
        a,b = replay_steps733(s)
        self.assertEqual((a.remaining,b.remaining),(200,100))
        self.assertEqual((a.fill.shares,b.fill.shares),(100,100))
        self.assertEqual(replay_steps733(s,before=s.cutoff),(a,))
        self.assertEqual(replay_steps733(s,before=T),())
        e = s.sessions[0]
        empty = replace(e,observations=())
        self.assertEqual(len(replay_steps733(replace(s,sessions=(empty,s.sessions[1])))),1)
        for before in (T-timedelta(seconds=1),s.cutoff+timedelta(seconds=1)):
            with self.assertRaises(ValueError):
                replay_steps733(s,before=before)
        with self.assertRaises(ValueError):
            replay_steps733(None)
