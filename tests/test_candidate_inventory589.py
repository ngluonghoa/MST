"""§589 independent variants retain complete manifest inventory."""
from dataclasses import replace
import unittest

from swing_trading.candidate_inventory589 import evaluate_variants589, keys589
from swing_trading.contracts import Strategy
from swing_trading.engine import BaselinePreviewRequest375
from test_b8_base415 import fixture


class CandidateInventory589Tests(unittest.TestCase):
    def test_no_first_match_and_independent_strategies(self):
        d,p=fixture()
        req=tuple(BaselinePreviewRequest375("B8",s,v,p) for s in Strategy
                  for v in ("B8/BASE","B8/INTRADAY_RVOL_TOD_PENDING"))
        r=evaluate_variants589(d,requests=req)
        self.assertEqual(tuple(x.key for x in r.rows),keys589())
        self.assertEqual(sum(x.reason=="EVALUATED_UNVERIFIED" for x in r.rows),4)
        self.assertEqual(r,evaluate_variants589(d,requests=req[::-1]))
        self.assertFalse(r.action_eligible)

    def test_missing_and_malformed_variant_preserved(self):
        d,p=fixture()
        a=BaselinePreviewRequest375("B8",Strategy.SHORT,"B8/BASE",p)
        b=replace(a,variant_id="B8/INTRADAY_RVOL_TOD_PENDING",plan=replace(p,target_index=True))
        r=evaluate_variants589(d,requests=(a,b))
        rows={x.key.variant_id:x for x in r.rows if x.key.zone_id=="B8" and x.key.strategy is Strategy.SHORT}
        self.assertEqual(rows[a.variant_id].reason,"EVALUATED_UNVERIFIED")
        self.assertEqual(rows[b.variant_id].reason,"CONFIG_REJECTED")
        self.assertTrue(all(x.reason=="NOT_REQUESTED" for x in evaluate_variants589(d,requests=()).rows))

    def test_duplicate_and_unknown_scope(self):
        d,p=fixture()
        a=BaselinePreviewRequest375("B8",Strategy.SHORT,"B8/BASE",p)
        for req in ((a,a),(replace(a,variant_id="B8/WRONG"),),[a],(None,)):
            with self.assertRaises(ValueError):
                evaluate_variants589(d,requests=req)
