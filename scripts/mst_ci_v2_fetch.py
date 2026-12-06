"""Read-only download of exact historical V2 artifacts using GitHub CLI."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from scripts.mst_ci_v2_worker import MANIFEST, MANIFEST_BLOB, git
from scripts.mst_ci_v2_plan import require
from scripts.mst_ci_v2_replay import load_json

REPO = 'ngluonghoa/MST'


def get(path):
    return json.loads(subprocess.check_output(['gh','api','--method','GET','repos/'+REPO+path]))


def download(root):
    require(git('hash-object',str(MANIFEST)) == MANIFEST_BLOB, 'MANIFEST_BLOB')
    manifest = load_json(MANIFEST.read_bytes())
    require(manifest['repository'] == REPO, 'EVIDENCE_REPOSITORY')
    for run in (47481801625,47481801752):
        row = get('/actions/runs/'+str(run))
        require(row['id']==run and row['head_sha']==manifest['proof_sha'] and row['run_attempt']==1 and row['status']=='completed' and row['conclusion']=='success' and row['event']=='push', 'HISTORICAL_NATIVE_STATUS')
    root.mkdir(parents=True,exist_ok=False)
    pins = manifest['artifacts']
    require(len(pins)==len({p['id'] for p in pins})==18, 'ARTIFACT_COUNT')
    for pin in pins:
        ident = pin['id']
        require(type(ident) is int and ident>0, 'ARTIFACT_ID')
        path = '/actions/artifacts/'+str(ident)
        row = get(path)
        require(row['id']==ident and row['name']==pin['name'] and row['digest']=='sha256:'+pin['sha256'] and row['workflow_run']['id']==pin['run'] and row['expired'] is False, 'NATIVE_ARTIFACT_DRIFT')
        dst = root/('github-actions-artifact-'+str(ident)+'.zip')
        with dst.open('xb') as out:
            subprocess.run(['gh','api','--method','GET','repos/'+REPO+path+'/zip'],stdout=out,check=True)
        require(hashlib.sha256(dst.read_bytes()).hexdigest()==pin['sha256'], 'ARTIFACT_SHA256')
    print('MST_V2_HISTORICAL_ARTIFACTS 18 verified; no acceptance authority')


if __name__ == '__main__':
    if len(sys.argv)!=2:
        raise SystemExit('usage: mst_ci_v2_fetch OUTPUT_DIR')
    download(Path(sys.argv[1]))
