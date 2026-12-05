"""Diagnostic §1128 exact output comparator, no engineering acceptance authority."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time


OLD = '38c2b0a6c0cdf531e5b3ade6d68950d1cbeed97a'
NEW = 'b40f669c0eb81b01f722376a301899a4dc1bdec2'
PINS = {'tests/test_synthetic_benchmark_archive1110.py':'23ddea6ee98128ce3f7d643daf0ca8a7349c9327',
        'tests/test_synthetic_benchmark_detail1127.py':'78143ff227e22714989dd417f757341d8e09d275',
        'tests/test_synthetic_benchmark_detail1128.py':'84c72db4cac1a099959f4e0ab0e61d20932b6ba3',
        'src/swing_trading/synthetic_benchmark_detail1119.py':'7d46504303c4c267f3fb27c30f698f4729f58629'}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def git(*args):
    return subprocess.check_output(['git',*args],text=True).strip()


def blob(path):
    data=Path(path).read_bytes()
    return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def encoded(data):
    return base64.b64encode(data).decode('ascii')


def run(mode, expected_sha, output):
    require(mode in ('baseline','candidate'),'MODE')
    require(git('rev-parse','HEAD')==expected_sha and not git('status','--porcelain','--untracked-files=no'),'CHECKOUT_IDENTITY')
    require(blob('src/swing_trading/replay.py')==(OLD if mode=='baseline' else NEW),'REPLAY_BLOB')
    for path,pin in PINS.items():
        require(blob(path)==pin,'FIXTURE_BLOB:'+path)
    root=Path.cwd().resolve()
    sys.path[:0]=[str(root/'src'),str(root/'tests')]
    import swing_trading.replay as replay
    from test_synthetic_benchmark_archive1110 import archive1110
    from test_synthetic_benchmark_detail1127 import output_fixture1127
    from swing_trading.synthetic_benchmark_detail1119 import verify1128
    require(Path(replay.__file__).resolve()==root/'src/swing_trading/replay.py','IMPORT_IDENTITY')
    start=time.perf_counter()
    o=output_fixture1127()
    build=time.perf_counter()-start
    start=time.perf_counter()
    rebuilt=verify1128(archive1110(),o)
    rebuild=time.perf_counter()-start
    require(rebuilt==o,'INDEPENDENT_REBUILD')
    try:
        verify1128(archive1110(),None)
    except ValueError as exc:
        rejection=str(exc)
    else:
        raise ValueError('MISSING_TYPED_REJECTION')
    require(rejection=='MST_1128_TYPED_DETAILED_OUTPUT','REJECTION_DRIFT')
    proof={'input_digest':o.inputs.digest,'dataset_bytes':encoded(o.inputs.dataset_bytes),
           'output_digest':o.digest,'completed_at':o.completed_at.isoformat(),
           'counts':[[k.value,n] for k,n in o.counts],
           'artifacts':[[a.kind.value,a.artifact_id,a.digest,encoded(a.content)] for a in o.artifacts],
           'typed_rejection':rejection,'independent_rebuild':True}
    require(not git('status','--porcelain','--untracked-files=no'),'TRACKED_SOURCE_DRIFT')
    report={'mode':mode,'sha':expected_sha,'tree':git('rev-parse','HEAD^{tree}'),'python':f'{sys.version_info.major}.{sys.version_info.minor}',
            'proof':proof,'proof_sha256':hashlib.sha256(canonical(proof)).hexdigest(),'build_seconds':build,'rebuild_seconds':rebuild,'acceptance_authority':False}
    with Path(output).open('xb') as f:
        f.write(canonical(report))


def compare(a,b,baseline_sha,candidate_sha,python):
    require(a['mode']=='baseline' and b['mode']=='candidate' and a['sha']==baseline_sha and b['sha']==candidate_sha and a['python']==b['python']==python,'PAIR_IDENTITY')
    for r in (a,b):
        require(r['acceptance_authority'] is False and r['proof_sha256']==hashlib.sha256(canonical(r['proof'])).hexdigest(),'PROOF_HASH')
        p=r['proof'];require(p['independent_rebuild'] is True and p['typed_rejection']=='MST_1128_TYPED_DETAILED_OUTPUT','REBUILD_OR_REJECTION')
        require(bool(p['artifacts']),'EMPTY_ARTIFACTS')
        for _,_,h,content in p['artifacts']:
            require(hashlib.sha256(base64.b64decode(content,validate=True)).hexdigest()==h,'ARTIFACT_HASH')
        require(all(type(r[k]) in (int,float) and 0<r[k]<float('inf') for k in ('build_seconds','rebuild_seconds')),'TIMING')
    require(a['proof']==b['proof'],'EXACT_OUTPUT_BYTES_DRIFT')
    return {'python':python,'proof_sha256':a['proof_sha256'],'artifacts':len(a['proof']['artifacts']),
            'baseline_seconds':[a['build_seconds'],a['rebuild_seconds']], 'candidate_seconds':[b['build_seconds'],b['rebuild_seconds']],
            'exact_bytes_equal':True,'acceptance_authority':False}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=('run','compare'));p.add_argument('args',nargs='+');a=p.parse_args()
    if a.action=='run':
        run(*a.args)
    else:
        x,y,base,head,py=a.args
        print('MST_UTC_COMPARE '+json.dumps(compare(json.loads(Path(x).read_text()),json.loads(Path(y).read_text()),base,head,py),sort_keys=True))
