import copy
import hashlib
import unittest
from scripts.mst_ci_v2_profile import build, restore, encoded, digest


class TimingProfileTests(unittest.TestCase):
    def setUp(self):
        self.groups = {'test_a': ['a#1'], 'test_b': ['b#1']}
        self.inv = ['a#1', 'b#1']
        self.manifest = encoded({'test_blob_pins': {'tests/test_b.py': 'b'*40, 'tests/test_a.py': 'a'*40, 'tests/helper.py': 'c'*40}, 'source_tree': 'd'*40, 'inventory_sha256': digest(self.inv)})
        h = {'groups': self.groups, 'inventory': self.inv, 'warm_ms': {'test_a': 1, 'test_b': 4}, 'cold_ms': {'test_a': 2, 'test_b': 5}}
        self.history = {'3.11': h, '3.12': copy.deepcopy(h)}
        self.profile = build(self.history, self.manifest)

    def restore(self, profile=None, **kw):
        raw = encoded(self.profile if profile is None else profile)
        defaults = dict(profile_bytes=raw, expected_sha256=hashlib.sha256(raw).hexdigest(), manifest_bytes=self.manifest, source_tree='d'*40, version='3.11', inventory=self.inv, groups=self.groups)
        defaults.update(kw)
        return restore(**defaults)

    def test_roundtrip_and_new_module(self):
        self.assertEqual(self.restore(), self.history['3.11'])
        self.assertEqual(self.restore(inventory=['a#1','new#1','b#1'], groups=dict(self.groups,test_new=['new#1'])), self.history['3.11'])
        self.assertEqual(self.profile, build(self.history, self.manifest))
        self.assertFalse(self.profile['acceptance_authority'])
        self.assertFalse(self.profile['dispatch_authority'])

    def test_pin_source_and_manifest_drift(self):
        for kw in ({'expected_sha256': '0'*64}, {'source_tree': 'e'*40}, {'manifest_bytes': self.manifest+b' '}):
            with self.subTest(kw=kw), self.assertRaisesRegex(ValueError, 'PROFILE_(PIN|IDENTITY)'):
                self.restore(**kw)

    def test_discovery_and_group_drift(self):
        for inv, groups in ((list(reversed(self.inv)),self.groups), (['a#1'],{'test_a':['a#1']}), (self.inv,{'test_a':['b#1'],'test_b':['a#1']}), (self.inv,dict(self.groups,test_new=['a#1']))):
            with self.subTest(groups=groups), self.assertRaisesRegex(ValueError, 'PROFILE_(DISCOVERY|GROUPS)'):
                self.restore(inventory=inv,groups=groups)

    def test_malformed_weights_versions_and_authority(self):
        for bad in ([0,4],[True,4],[1],[1,3600001]):
            p=copy.deepcopy(self.profile);p['versions']['3.12']['warm_ms']=bad
            with self.assertRaisesRegex(ValueError,'PROFILE_WEIGHTS'):
                self.restore(p)
        for k in ('acceptance_authority','dispatch_authority'):
            p=copy.deepcopy(self.profile);p[k]=True
            with self.assertRaisesRegex(ValueError,'PROFILE_IDENTITY'):
                self.restore(p)
        p=copy.deepcopy(self.profile);del p['versions']['3.12']
        with self.assertRaisesRegex(ValueError,'PROFILE_VERSIONS'):
            self.restore(p)

    def test_duplicate_json_and_bad_export(self):
        raw=encoded(self.profile)[:-1]+b',"schema":"duplicate"}'
        with self.assertRaisesRegex(ValueError,'DUPLICATE_PROFILE_KEY'):
            self.restore(profile_bytes=raw,expected_sha256=hashlib.sha256(raw).hexdigest())
        h=copy.deepcopy(self.history);h['3.11']['cold_ms']['extra']=3
        with self.assertRaisesRegex(ValueError,'PROFILE_WEIGHT_MODULES'):
            build(h,self.manifest)
