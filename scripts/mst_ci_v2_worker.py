"""Isolated V2 worker experiment; independent layout rebuild, no acceptance authority."""
from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from scripts.mst_ci_v2_plan import digest, require, fixture_guard
from scripts.mst_ci_v2_replay import replay, fresh_plan, load_json, hash_bytes, coverage_arcs
from scripts.mst_ci_v2_runtime_input import runtime_history
from scripts.mst_ci_v2_requalification import qualification_pins
from scripts.mst_ci_v2_utc_candidate import timing_source

MANIFEST = Path('docs/MST_CI_V2_EVIDENCE_PIN.json')
MANIFEST_BLOB = '9b85ed077b679188e516a549d9ac82f27da7d614'
MODES = {'rolling': (4,1), 'affinity': (4,1), 'hybrid': (4,2), 'six': (6,1), 'eight': (8,1)}


def git(*args, cwd=None):
    return subprocess.check_output(['git',*args], cwd=cwd, text=True).strip()


def layout(artifacts, mode, *, profile=None, profile_pin=None):
    from scripts import mst_ci_shard_benchmark as bench
    require(mode in MODES, 'MODE')
    require(git('hash-object',str(MANIFEST)) == MANIFEST_BLOB, 'MANIFEST_BLOB')
    manifest_bytes = MANIFEST.read_bytes()
    manifest = load_json(manifest_bytes)
    source_tree = git('rev-parse','HEAD:src')
    timing_tree = timing_source(source_tree, manifest['source_tree'], requested=os.environ.get('MST_V2_UTC_CANDIDATE'), fixture_request=os.environ.get('MST_V2_FIXTURE_QUALIFICATION'), profile=profile, git=git)
    pins = qualification_pins(manifest['test_blob_pins'], requested=os.environ.get('MST_V2_FIXTURE_QUALIFICATION'), source_tree=timing_tree, git=git)
    fixture_guard(Path.cwd(),pins)
    require(not git('status','--porcelain','--untracked-files=no'), 'TRACKED_WORKTREE_DIRTY')
    ident = bench.identity()
    inventory, groups = bench.discover()
    history = runtime_history(lambda: replay(artifacts,manifest), manifest_bytes, timing_tree,
                              ident['python'], list(inventory), groups,
                              profile=profile, profile_pin=profile_pin)
    shards, workers = MODES[mode]
    affinity = fresh_plan(history,list(inventory),groups,shards=shards,workers=workers)
    if mode == 'rolling':
        schedule = bench.scheduling_plan(inventory,groups,ident)
        require(schedule['mode'] == 'rolling','ROLLING_PROFILE_REQUIRED')
        selected = []
        for part in bench.PARTS:
            keys = {k for m in schedule['bins'][part] for k in groups[m]}
            selected.append([k for k in inventory if k in keys])
        schedule_hash = digest(schedule)
    else:
        selected = affinity['selected']
        schedule_hash = digest(affinity)
    flat = [k for lane in selected for k in lane]
    require(len(selected) == shards*workers and len(flat) == len(set(flat)) == len(inventory) and set(flat) == set(inventory) and all(selected), 'LAYOUT_PARTITION')
    return {'identity':ident,'mode':mode,'shards':shards,'workers':workers,'manifest_blob':MANIFEST_BLOB,
            'inventory':list(inventory),'groups_sha256':digest(groups),'schedule_sha256':schedule_hash,
            'selected':selected,'acceptance_authority':False},inventory


def cpu_capacity():
    from scripts.mst_ci_v2_cpu import evidence
    return evidence()['capacity']


def verify_lanes(expected, lane_receipts):
    """The aggregate independently checks identity, plan, ordered selection, all outcomes."""
    require(type(lane_receipts) is dict and set(lane_receipts) == set(range(len(expected['selected']))), 'LANE_SET')
    combined, arcs = {}, set()
    for lane, selected in enumerate(expected['selected']):
        r, c = lane_receipts[lane]
        require(r['identity'] == expected['identity'] and r['layout_sha256'] == digest(expected) and r['lane'] == lane, 'LANE_IDENTITY')
        require(r['selected'] == selected and len(selected) == len(set(selected)) and set(r['outcomes']) == set(selected) == set(r['test_seconds']), 'LANE_SELECTION')
        require(all(v == ['PASS',''] for v in r['outcomes'].values()) and not combined.keys() & r['outcomes'].keys(), 'LANE_OUTCOME')
        elapsed = r['elapsed_seconds']
        require(type(elapsed) in (int,float) and math.isfinite(elapsed) and elapsed > 0 and all(type(t) in (int,float) and math.isfinite(t) and t >= 0 for t in r['test_seconds'].values()) and sum(r['test_seconds'].values()) <= elapsed + .01, 'LANE_TIMING')
        require(hash_bytes(c) == r['coverage_sha256'], 'LANE_COVERAGE_HASH')
        arcs.update(coverage_arcs(c))
        combined.update(r['outcomes'])
    require(set(combined) == set(expected['inventory']), 'LANE_UNION')
    return combined,arcs


def run_child(artifacts, mode, lane, out, *, profile=None, profile_pin=None):
    from scripts import mst_ci_shard_benchmark as bench
    from scripts.mst_ci_v2_replay import hash_bytes
    import coverage
    out.mkdir(parents=True,exist_ok=False)
    require(not any(m == 'swing_trading' or m.startswith('swing_trading.') for m in sys.modules), 'SOURCE_IMPORTED_BEFORE_COVERAGE')
    cov = coverage.Coverage(config_file='scripts/mst_ci_shard_benchmark.coveragerc',data_file=str(out/'.coverage'))
    cov.start()
    try:
        expected, inventory = layout(artifacts,mode,profile=profile,profile_pin=profile_pin)
        import swing_trading
        require(Path(swing_trading.__file__).resolve().is_relative_to(Path.cwd().resolve()/'src'), 'CHILD_IMPORT_SOURCE_DRIFT')
        require(type(lane) is int and 0 <= lane < len(expected['selected']), 'LANE_NUMBER')
        selected = expected['selected'][lane]
        cases = [(key,inventory[key]) for key in selected]
        started = time.perf_counter()
        result = unittest.TextTestRunner(verbosity=2,resultclass=lambda *a: bench.RecordedResult(*a,expected=cases)).run(unittest.TestSuite(t for _,t in cases))
        elapsed = time.perf_counter()-started
    finally:
        cov.stop(); cov.save()
    require(result.wasSuccessful() and result.testsRun == len(selected) and set(result.outcomes) == set(selected) == set(result.started), 'CHILD_REGRESSION')
    require(bench.identity() == expected['identity'] and not git('status','--porcelain','--untracked-files=no'), 'CHILD_SOURCE_DRIFT')
    r = {'identity':expected['identity'],'layout_sha256':digest(expected),'lane':lane,'selected':selected,'outcomes':result.outcomes,'test_seconds':result.elapsed,'elapsed_seconds':elapsed,'coverage_sha256':hash_bytes((out/'.coverage').read_bytes())}
    (out/'receipt.json').write_text(json.dumps(r,sort_keys=True))


def run_outer(artifacts, mode, part, out, *, profile=None, profile_pin=None):
    from scripts.mst_ci_v2_cpu import evidence
    start=time.perf_counter()
    expected,_ = layout(artifacts,mode,profile=profile,profile_pin=profile_pin)
    require(type(part) is int and 0 <= part < expected['shards'], 'OUTER_PART')
    workers = expected['workers']; cpu = evidence(); capacity = cpu['capacity']
    if workers > 1:
        require(capacity is not None and capacity >= workers,'WORKER_CPU_CAPACITY')
    out.mkdir(parents=True,exist_ok=False)
    root = Path.cwd().resolve(); procs=[]; worktrees=[]
    with tempfile.TemporaryDirectory(prefix='mst-v2-worker-') as tmp:
        try:
            for lane in range(part*workers,(part+1)*workers):
                checkout = Path(tmp)/str(lane)
                subprocess.run(['git','worktree','add','--detach',str(checkout),expected['identity']['sha']],check=True,stdout=subprocess.DEVNULL)
                worktrees.append(checkout)
                env = dict(os.environ,PYTHONPATH=os.pathsep.join((str(checkout/'src'),str(checkout))),GITHUB_WORKSPACE=str(checkout))
                env.pop('COVERAGE_FILE',None); env.pop('COVERAGE_RCFILE',None)
                args = [sys.executable,'-m','scripts.mst_ci_v2_worker','child',str(artifacts),mode,str(lane),str(out/str(lane))]
                if profile is not None:
                    args.extend(['--profile',str(Path(profile).absolute()),'--profile-pin',profile_pin])
                procs.append(subprocess.Popen(args,cwd=checkout,env=env))
            failures = [p.wait() for p in procs]
            require(not any(failures),'WORKER_EXIT')
        finally:
            for p in procs:
                if p.poll() is None:
                    p.terminate(); p.wait()
            for checkout in reversed(worktrees):
                subprocess.run(['git','worktree','remove','--force',str(checkout)],check=True,stdout=subprocess.DEVNULL)
    require(Path.cwd().resolve()==root and not git('status','--porcelain','--untracked-files=no'),'PARENT_SOURCE_DRIFT')
    (out/'outer.json').write_text(json.dumps({'identity':expected['identity'],'layout_sha256':digest(expected),'part':part,'workers':workers,'cpu_capacity':capacity,'cpu_evidence':cpu,'wall_seconds':time.perf_counter()-start},sort_keys=True))


def read_mode(artifacts,mode,root,*,profile=None,profile_pin=None,verified_coverage=None):
    expected,_ = layout(artifacts,mode,profile=profile,profile_pin=profile_pin)
    require(root.is_dir() and not root.is_symlink() and {p.name for p in root.iterdir()} == {str(i) for i in range(expected['shards'])},'OUTER_SET')
    receipts={}; outer=[]
    for part in range(expected['shards']):
        folder=root/str(part); lanes=range(part*expected['workers'],(part+1)*expected['workers'])
        require(folder.is_dir() and not folder.is_symlink() and {p.name for p in folder.iterdir()} == {'outer.json',*(str(i) for i in lanes)},'OUTER_FILES')
        require((folder/'outer.json').is_file() and not (folder/'outer.json').is_symlink(),'OUTER_RECEIPT_TYPE')
        p=load_json((folder/'outer.json').read_bytes())
        require(p['identity']==expected['identity'] and p['layout_sha256']==digest(expected) and p['part']==part and p['workers']==expected['workers'] and type(p['wall_seconds']) in (int,float) and math.isfinite(p['wall_seconds']) and p['wall_seconds']>0,'OUTER_IDENTITY')
        require(p['cpu_capacity']==p['cpu_evidence']['capacity'] and (expected['workers']==1 or (type(p['cpu_capacity']) is int and p['cpu_capacity']>=expected['workers'])),'OUTER_CPU_EVIDENCE')
        outer.append(p['wall_seconds'])
        for lane in lanes:
            d=folder/str(lane)
            require(d.is_dir() and not d.is_symlink() and {x.name for x in d.iterdir()}=={'receipt.json','.coverage'} and all(x.is_file() and not x.is_symlink() for x in d.iterdir()),'LANE_FILES')
            receipt=load_json((d/'receipt.json').read_bytes())
            require(receipt['elapsed_seconds'] <= p['wall_seconds'] + .01, 'OUTER_LANE_TIMING')
            receipts[lane]=(receipt,(d/'.coverage').read_bytes())
    outcomes,arcs=verify_lanes(expected,receipts)
    if verified_coverage is not None:
        verified_coverage(tuple(receipts[i][1] for i in sorted(receipts)))
    return expected,outcomes,arcs,outer


def compare(artifacts,baseline,candidate,mode,*,profile=None,profile_pin=None):
    a,ao,ac,at=read_mode(artifacts,'rolling',baseline,profile=profile,profile_pin=profile_pin)
    b,bo,bc,bt=read_mode(artifacts,mode,candidate,profile=profile,profile_pin=profile_pin)
    require(a['identity']==b['identity'] and a['inventory']==b['inventory'] and ao==bo and ac==bc,'PAIRED_PARITY')
    return {'identity':a['identity'],'mode':mode,'test_count':len(ao),'outcomes_sha256':digest(ao),'coverage_arcs':len(ac),'coverage_sha256':digest(sorted(ac)),'baseline_outer_seconds':at,'candidate_outer_seconds':bt,'acceptance_authority':False}


def main():
    p=argparse.ArgumentParser(); p.add_argument('action',choices=('child','outer','preflight','compare'));p.add_argument('artifacts',type=Path);p.add_argument('mode',choices=MODES);p.add_argument('rest',nargs='*')
    p.add_argument('--profile',type=Path);p.add_argument('--profile-pin')
    a=p.parse_args();artifacts=a.artifacts.resolve()
    profile=a.profile.absolute() if a.profile is not None else None
    kwargs={'profile':profile,'profile_pin':a.profile_pin}
    if a.action=='preflight':
        from scripts.mst_ci_v2_cpu import evidence
        expected,_=layout(artifacts,a.mode,**kwargs);cpu=evidence();print('MST_V2_PREFLIGHT '+json.dumps({'identity':expected['identity'],'test_count':len(expected['inventory']),'layout_sha256':digest(expected),'cpu_capacity':cpu['capacity'],'cpu_evidence':cpu,'acceptance_authority':False},sort_keys=True))
    elif a.action=='compare':
        print('MST_V2_COMPARE '+json.dumps(compare(artifacts,Path(a.rest[0]),Path(a.rest[1]),a.mode,**kwargs),sort_keys=True))
    else:
        fn=run_child if a.action=='child' else run_outer
        fn(artifacts,a.mode,int(a.rest[0]),Path(a.rest[1]).resolve(),**kwargs)


if __name__ == '__main__':
    main()
