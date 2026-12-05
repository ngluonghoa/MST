import unittest
from scripts.mst_ci_v2_rebalance import rebalance


class RebalanceTests(unittest.TestCase):
    def setUp(self):
        self.groups = {f'm{i}': [f'm{i}#1'] for i in range(10)}
        self.inv = [k for keys in self.groups.values() for k in keys]
        self.scenarios = {n: {m: 10 + ((i+j)*7)%31 for i,m in enumerate(self.groups)}
                          for j,n in enumerate(('a','b','hold'))}
        self.cohorts = (('m0','m1'),)

    def run_plan(self, scenarios=None, **kw):
        return rebalance(self.inv,self.groups,scenarios or self.scenarios,cohorts=self.cohorts,**kw)

    def test_deterministic_complete_partition(self):
        p = self.run_plan(workers=2)
        self.assertEqual(p,self.run_plan(workers=2))
        self.assertEqual(sorted(k for b in p['plan']['selected'] for k in b), sorted(self.inv))
        self.assertEqual(sum(set(self.cohorts[0]) <= set(b) for b in p['plan']['bins']),1)
        self.assertFalse(p['dispatch_authority'])

    def test_holdout_does_not_train(self):
        a = self.run_plan(holdout='hold')
        b = self.run_plan({**self.scenarios,'hold':{m:1000 for m in self.groups}},holdout='hold')
        self.assertEqual(a['plan'],b['plan'])
        self.assertEqual(a['training_sha256'],b['training_sha256'])
        self.assertNotEqual(a['loads_ms']['hold'],b['loads_ms']['hold'])

    def test_invalid_scenarios_fail_closed(self):
        for s in ({'a':{}},{**self.scenarios,'bad':{}},{**self.scenarios,'a':dict(self.scenarios['a'],m0=True)}):
            with self.assertRaises(ValueError): self.run_plan(s)
        with self.assertRaisesRegex(ValueError,'HOLDOUT_UNKNOWN'): self.run_plan(holdout='x')
