"""Synthetic evidence tests; no live GitHub access or historical artifact dependency."""
import copy
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
import zipfile
from scripts.mst_ci_v2_plan import digest
from scripts.mst_ci_v2_replay import replay, fresh_plan, hash_bytes, load_json
from scripts.mst_ci_v2_worker import verify_lanes


def cov_bytes(root, arcs):
    p=Path(root)/'tmp.sqlite'
    with closing(sqlite3.connect(p)) as db, db:
        db.executescript("create table meta(key,value); insert into meta values('has_arcs','1'); create table file(id,path); insert into file values(1,'src/fake.py'); create table context(id,context); insert into context values(1,''); create table arc(file_id,context_id,fromno,tono);")
        db.executemany('insert into arc values(1,1,?,?)',[(n,n+1) for n in arcs])
    data=p.read_bytes();p.unlink();return data


class V2EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        self.inv=[f'm{i}#1' for i in range(4)];self.groups={f'm{i}':[k] for i,k in enumerate(self.inv)}
        self.bins={str(i):[f'm{i}'] for i in range(4)}
        self.outcomes={k:['PASS',''] for k in self.inv}
        arc_sig=digest(sorted([('src/fake.py','',i,i+1) for i in range(4)]))
        self.manifest={'schema':'mst.ci.v2.evidence.pinned.v1','repository':'ngluonghoa/MST','proof_sha':'a'*40,'proof_tree':'b'*40,'inventory_sha256':digest(self.inv),'outcomes_sha256':digest(self.outcomes),'coverage_arcs':{p:{'count':4,'sha256':arc_sig} for p in ('3.11','3.12')},'artifacts':[]}
        for py in ('3.11','3.12'):
            for mode in ('serial','static','rolling'):
                for part in (['serial'] if mode=='serial' else '0123'):
                    self.write(py,mode,part)

    def write(self,py,mode,part):
        run='47481801625' if mode=='rolling' else '47481801752'
        prefix='mst-shadow-' if mode=='rolling' else 'mst-adaptive-serial-' if mode=='serial' else 'mst-adaptive-legacy-'
        name=prefix+run+'-1-'+py+('' if mode=='serial' else '-'+part)
        selected=self.inv if mode=='serial' else [self.inv[int(part)]]
        data=cov_bytes(self.root,range(4) if mode=='serial' else [int(part)])
        r={'identity':{'sha':'a'*40,'tree':'b'*40,'pr_head':'a'*40,'pr_base':None,'event':'push','run':run,'attempt':'1','python':py},'part':part,'inventory':self.inv,'groups':self.groups,'bins':self.bins,'plan_sha256':digest([self.groups,self.bins]),'schedule':{'mode':mode},'estimated_ms':[1]*4,'selected':selected,'outcomes':{k:self.outcomes[k] for k in selected},'test_seconds':{k:.1 for k in selected},'elapsed_seconds':1,'coverage_sha256':hash_bytes(data)}
        pin={'id':len(self.manifest['artifacts'])+1,'name':name,'run':int(run)}
        self.pack(pin,r,data);self.manifest['artifacts'].append(pin)

    def path(self,pin):
        return self.root/f"github-actions-artifact-{pin['id']}.zip"

    def pack(self,pin,r,data):
        with zipfile.ZipFile(self.path(pin),'w') as z:
            z.writestr('receipt.json',json.dumps(r));z.writestr('.coverage',data)
        pin['sha256']=hash_bytes(self.path(pin).read_bytes())

    def alter(self,index,fn):
        pin=self.manifest['artifacts'][index]
        with zipfile.ZipFile(self.path(pin)) as z:
            r=load_json(z.read('receipt.json'));data=z.read('.coverage')
        r,data=fn(r,data);self.pack(pin,r,data)

    def test_verified_replay_and_fresh_extension(self):
        result=replay(self.root,self.manifest)
        self.assertEqual(set(result),{'3.11','3.12'})
        h=result['3.11'];p=fresh_plan(h,self.inv,self.groups,cohorts=())
        self.assertEqual(sorted(k for lane in p['selected'] for k in lane),self.inv)
        ext={**self.groups,'new':['new#1']};plan=fresh_plan(h,[*self.inv,'new#1'],ext,cohorts=())
        self.assertIn('new#1',[k for lane in plan['selected'] for k in lane])
        with self.assertRaisesRegex(ValueError,'FRESH_DISCOVERY_DRIFT'):
            fresh_plan(h,list(reversed(self.inv)),self.groups,cohorts=())

    def test_duplicate_and_hash_fail_closed(self):
        bad=copy.deepcopy(self.manifest);bad['artifacts'][1]=bad['artifacts'][0]
        with self.assertRaisesRegex(ValueError,'EVIDENCE_ARTIFACT_SET'):
            replay(self.root,bad)
        bad=copy.deepcopy(self.manifest);bad['artifacts'][1]['sha256']='0'*64
        with self.assertRaisesRegex(ValueError,'ARTIFACT_SHA256'):
            replay(self.root,bad)
        with self.assertRaisesRegex(ValueError,'DUPLICATE_JSON_KEY'):
            load_json('{"x":1,"x":2}')

    def test_rehashed_wrong_identity_fails(self):
        self.alter(1,lambda r,c:({**r,'identity':{**r['identity'],'attempt':'2'}},c))
        with self.assertRaisesRegex(ValueError,'ARTIFACT_IDENTITY'):
            replay(self.root,self.manifest)

    def test_rehashed_arc_drift_fails(self):
        data=cov_bytes(self.root,[9]);self.alter(1,lambda r,c:({**r,'coverage_sha256':hash_bytes(data)},data))
        with self.assertRaisesRegex(ValueError,'HISTORICAL_PARITY'):
            replay(self.root,self.manifest)

    def test_lane_verifier(self):
        data=cov_bytes(self.root,[0]);e={'identity':{'sha':'a'},'inventory':['a','b'],'selected':[['a'],['b']]}
        rows={i:({'identity':e['identity'],'layout_sha256':digest(e),'lane':i,'selected':[k],'outcomes':{k:['PASS','']},'test_seconds':{k:.1},'elapsed_seconds':1,'coverage_sha256':hash_bytes(data)},data) for i,k in enumerate(e['inventory'])}
        outcomes,arcs=verify_lanes(e,rows)
        self.assertEqual(set(outcomes),{'a','b'});self.assertEqual(len(arcs),1)
        for field,value in [('identity',{}),('layout_sha256','x'),('lane',1),('selected',['b']),('outcomes',{'a':['SKIP','']}),('test_seconds',{'a':2}),('elapsed_seconds',float('inf')),('coverage_sha256','0'*64)]:
            with self.subTest(field=field):
                bad=copy.deepcopy(rows);bad[0][0][field]=value
                with self.assertRaises(ValueError):verify_lanes(e,bad)
        with self.assertRaisesRegex(ValueError,'LANE_SET'):
            verify_lanes(e,{0:rows[0]})
