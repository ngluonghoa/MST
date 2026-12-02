"""§638 replay protective exit evidence independently using explicit historical positions; fixture-only."""
from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.cross_zone_validation630 import ExitRequest638, exit_replay638, replay_cross_zone630
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from test_protective_exit597 import fixture597
from test_unified_mode459 import profile
from test_validation_replay461 import schedule

class ExitReplay638Tests(unittest.TestCase):
    def test_protective_exit_independent_of_sell_candidate_and_no_position_inference(self):
        d,pos=fixture597()
        p=schedule((d.as_of_utc,d.as_of_utc+timedelta(seconds=1)),profile(()))
        rows=tuple(s.selected for _,bucket in d.buckets for s in bucket if s.selected is not None)
        keys=tuple(s.market_bar_key for _,bucket in d.buckets for s in bucket)
        r=replay_cross_zone630(p,instrument_id=d.instrument_id,exchange=d.exchange,
                                m5_armed=d.m5_armed,market_bar_keys=keys,source_rows=rows)
        a,b=r.private_frames
        req=ExitRequest638(a.cutoff_utc,Strategy.SHORT,(pos,),86400,Timeframe.M15)
        result=exit_replay638(r,requests=(req,))
        self.assertEqual(result[0].private_exit.state,"PROTECTIVE_EXIT_CANDIDATE")
        self.assertIsNone(result[0].private_exit.sell_quantity)
        self.assertEqual(result[1].reason,"EXIT_REQUEST_NOT_PROVIDED")
        absent=exit_replay638(r,requests=(replace(req,snapshots=()),))
        self.assertEqual(absent[0].private_exit.reason,"OPEN_POSITION_CANDIDATE_REQUIRED")
        self.assertFalse(result[0].private_exit.action_eligible)
        for bad in ((req,req),[req],(replace(req,cutoff_utc=p.frozen_at_utc),)):
            with self.assertRaises(ValueError):
                exit_replay638(r,requests=bad)
