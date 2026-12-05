import copy
import hashlib
from pathlib import Path
import tempfile
import unittest
from scripts.mst_ci_v2_plan import plan, verify, fixture_guard, choose_capacity, modeled_span


class V2PlanTests(unittest.TestCase):
    def setUp(self):
        self.groups = {f"m{i}": [f"m{i}#1", f"m{i}#2"] for i in range(12)}
        self.inv = [k for v in self.groups.values() for k in v]
        self.warm = {m: 10 + i for i,m in enumerate(self.groups)}
        self.cold = {m: 20 + 2*i for i,m in enumerate(self.groups)}
        self.cohorts = (("m0", "m1"), ("m5", "m9"))

    def make(self, **kw):
        return plan(self.inv,self.groups,self.warm,self.cold,cohorts=self.cohorts,**kw)

    def test_deterministic_partition_and_cohorts(self):
        p = self.make(workers=2)
        self.assertEqual(p,self.make(workers=2))
        self.assertEqual(sorted(k for b in p['selected'] for k in b),sorted(self.inv))
        for u in self.cohorts:
            self.assertEqual(sum(set(u) <= set(b) for b in p['bins']),1)
        for ids in p['selected']:
            self.assertEqual(ids,[k for k in self.inv if k in set(ids)])
        self.assertFalse(p['acceptance_authority'])
        self.assertFalse(p['dispatch_authority'])

    def test_rebuild_rejects_tamper(self):
        p = self.make()
        self.assertEqual(verify(p,self.inv,self.groups,self.warm,self.cold,cohorts=self.cohorts),p)
        for key,value in [('mix',99),('bins',[]),('selected',[]),('dispatch_authority',True)]:
            with self.subTest(key=key):
                bad=copy.deepcopy(p);bad[key]=value
                with self.assertRaisesRegex(ValueError,'PLAN_REBUILD_DRIFT'):
                    verify(bad,self.inv,self.groups,self.warm,self.cold,cohorts=self.cohorts)

    def test_fail_closed_invalid_inputs(self):
        for cohorts in [(('m0','missing'),),(('m0','m1'),('m1','m2'))]:
            with self.assertRaisesRegex(ValueError,'COHORT_PARTITION'):
                plan(self.inv,self.groups,self.warm,self.cold,cohorts=cohorts)
        for weights in [{},dict(self.warm,m0=True),dict(self.warm,m0=0)]:
            with self.assertRaisesRegex(ValueError,'WEIGHT_PARTITION'):
                plan(self.inv,self.groups,weights,self.cold,cohorts=self.cohorts)
        with self.assertRaisesRegex(ValueError,'DISCOVERY_PARTITION'):
            plan(self.inv[:-1],self.groups,self.warm,self.cold,cohorts=self.cohorts)

    def test_fixture_source_guard(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); (root/'tests').mkdir()
            pins={}
            for m in ['m0','m1']:
                path='tests/'+m+'.py'; data=b'x=1\n';(root/path).write_bytes(data)
                pins[path]=hashlib.sha1(b'blob 4\0'+data).hexdigest()
            fixture_guard(root,pins,cohorts=(('m0','m1'),))
            (root/'tests/m1.py').write_text('x=2\n')
            with self.assertRaisesRegex(ValueError,'FIXTURE_SOURCE_DRIFT'):
                fixture_guard(root,pins,cohorts=(('m0','m1'),))
            with self.assertRaisesRegex(ValueError,'FIXTURE_PIN_MISSING'):
                fixture_guard(root,{},cohorts=(('m0','m1'),))

    def test_fixture_guard_rejects_symlink_and_noncanonical_path(self):
        with tempfile.TemporaryDirectory(prefix='mst fixture ') as d:
            root=Path(d); (root/'tests').mkdir()
            data=b'x=1\n'; (root/'tests/m0.py').write_bytes(data)
            (root/'tests/m1.py').symlink_to(root/'tests/m0.py')
            expected=hashlib.sha1(b'blob 4\0'+data).hexdigest()
            pins={'tests/m0.py':expected}
            fixture_guard(root,pins,cohorts=())
            for bad in ({'tests/m1.py':expected},{'tests/../tests/m0.py':expected}):
                with self.assertRaisesRegex(ValueError,'FIXTURE_PATH'):
                    fixture_guard(root,bad,cohorts=())
            with self.assertRaisesRegex(ValueError,'FIXTURE_PIN_FORMAT'):
                fixture_guard(root,{'tests/m0.py':'not-a-blob'},cohorts=())

    def test_capacity_default_and_threshold(self):
        candidates={4:[100000]*8,6:[60000]*12,8:[50000]*16}
        self.assertEqual(choose_capacity(candidates,None)['shards'],4)
        self.assertEqual(choose_capacity(candidates,0)['shards'],4)
        self.assertEqual(choose_capacity(candidates,4)['shards'],4)
        self.assertEqual(choose_capacity(candidates,16)['shards'],8)
        self.assertFalse(choose_capacity(candidates,16)['dispatch_authority'])
        self.assertEqual(modeled_span([100,200,300],2,0),300)
        with self.assertRaises(ValueError):
            choose_capacity({4:[100]},8)
