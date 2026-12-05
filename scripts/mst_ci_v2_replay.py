"""Rebuild V2 timing inputs from pinned historical ZIPs, never live authority."""
from hashlib import sha256
from contextlib import closing
from io import BytesIO
import json
import math
from pathlib import Path
import sqlite3
import tempfile
import zipfile
from scripts.mst_ci_v2_plan import digest, require, plan


def unique(pairs):
    result = {}
    for k, v in pairs:
        require(k not in result, 'DUPLICATE_JSON_KEY')
        result[k] = v
    return result


def load_json(data):
    return json.loads(data, object_pairs_hook=unique)


def hash_bytes(data):
    return sha256(data).hexdigest()


def coverage_arcs(data):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / 'coverage.sqlite'
        path.write_bytes(data)
        with closing(sqlite3.connect(path)) as db:
            require(db.execute('pragma integrity_check').fetchone() == ('ok',), 'COVERAGE_INTEGRITY')
            require(db.execute("select value from meta where key='has_arcs'").fetchone() == ('1',), 'COVERAGE_BRANCH_REQUIRED')
            return set(db.execute('select file.path,context.context,arc.fromno,arc.tono from arc join file on arc.file_id=file.id join context on arc.context_id=context.id'))


def read_one(root, pin, manifest):
    p = Path(root) / ('github-actions-artifact-' + str(pin['id']) + '.zip')
    require(p.is_file() and not p.is_symlink(), 'ARTIFACT_MISSING')
    data = p.read_bytes()
    require(hash_bytes(data) == pin['sha256'], 'ARTIFACT_SHA256')
    with zipfile.ZipFile(BytesIO(data)) as z:
        require(len(z.namelist()) == 2 and set(z.namelist()) == {'receipt.json', '.coverage'} and z.testzip() is None, 'ARTIFACT_CONTENTS')
        r = load_json(z.read('receipt.json'))
        cov = z.read('.coverage')
    require(hash_bytes(cov) == r['coverage_sha256'], 'COVERAGE_SHA256')
    identity = r['identity']
    py, part = identity['python'], r['part']
    require(py in ('3.11','3.12') and part in ('serial','0','1','2','3'), 'ARTIFACT_PART')
    mode = 'serial' if part == 'serial' else r['schedule']['mode']
    require(mode in ('serial','static','rolling'), 'ARTIFACT_MODE')
    run = '47481801625' if mode == 'rolling' else '47481801752'
    name = ('mst-shadow-' if mode == 'rolling' else 'mst-adaptive-serial-' if mode == 'serial' else 'mst-adaptive-legacy-') + run + '-1-' + py + ('' if mode == 'serial' else '-' + part)
    require(pin['name'] == name and str(pin['run']) == run, 'ARTIFACT_NATIVE_PIN')
    require(identity == {'sha': manifest['proof_sha'], 'tree': manifest['proof_tree'], 'pr_head': manifest['proof_sha'], 'pr_base': None, 'event':'push','run':run,'attempt':'1','python':py}, 'ARTIFACT_IDENTITY')
    inv, groups, bins = r['inventory'], r['groups'], r['bins']
    flat = [k for ids in groups.values() for k in ids]
    modules = [m for b in bins.values() for m in b]
    require(len(inv) == len(set(inv)) == len(flat) == len(set(flat)) and set(inv) == set(flat) and digest(inv) == manifest['inventory_sha256'], 'HISTORICAL_INVENTORY')
    require(set(bins) == {'0','1','2','3'} and len(modules) == len(set(modules)) == len(groups) and set(modules) == set(groups) and digest([groups,bins]) == r['plan_sha256'], 'HISTORICAL_PLAN')
    selected = set(inv) if part == 'serial' else {k for m in bins[part] for k in groups[m]}
    require(r['selected'] == [k for k in inv if k in selected] and selected == set(r['outcomes']) == set(r['test_seconds']), 'HISTORICAL_SELECTION')
    require(all(v == ['PASS',''] for v in r['outcomes'].values()), 'HISTORICAL_OUTCOME')
    elapsed = r['elapsed_seconds']
    require(type(elapsed) in (int,float) and math.isfinite(elapsed) and elapsed > 0 and all(type(v) in (int,float) and math.isfinite(v) and v >= 0 for v in r['test_seconds'].values()) and sum(r['test_seconds'].values()) <= elapsed + .01, 'HISTORICAL_TIMING')
    return (py,mode,part), r, coverage_arcs(cov)


def replay(root, manifest):
    require(manifest['schema'] == 'mst.ci.v2.evidence.pinned.v1' and manifest['repository'] == 'ngluonghoa/MST', 'EVIDENCE_SCHEMA')
    pins = manifest['artifacts']
    require(len(pins) == len({p['id'] for p in pins}) == 18, 'EVIDENCE_ARTIFACT_SET')
    sets = {}
    for pin in pins:
        key, r, arcs = read_one(root,pin,manifest)
        require(key not in sets, 'DUPLICATE_ARTIFACT_PART')
        sets[key] = r,arcs
    result = {}
    for py in ('3.11','3.12'):
        serial, expected_arcs = sets[py,'serial','serial']
        inv, groups = serial['inventory'],serial['groups']
        expected = manifest['coverage_arcs'][py]
        require(len(expected_arcs) == expected['count'] and digest(sorted(expected_arcs)) == expected['sha256'] and digest(serial['outcomes']) == manifest['outcomes_sha256'], 'SERIAL_ORACLE')
        warm = {m:max(1,round(sum(serial['test_seconds'][k] for k in keys)*1000)) for m,keys in groups.items()}
        modes = {}
        for mode in ('static','rolling'):
            seen, union, times, signature = {},set(),{},None
            for part in '0123':
                r,a = sets[py,mode,part]
                require(r['inventory'] == inv and r['groups'] == groups and not seen.keys() & r['outcomes'].keys(), 'HISTORICAL_PARTITION')
                sig = (r['bins'],r['schedule'],r['estimated_ms'])
                require(signature is None or signature == sig, 'HISTORICAL_PLAN_DRIFT')
                signature = sig
                seen.update(r['outcomes']); union.update(a)
                for m in r['bins'][part]:
                    times[m] = max(1,round(sum(r['test_seconds'][k] for k in groups[m])*1000))
            require(seen == serial['outcomes'] and union == expected_arcs and set(times) == set(groups), 'HISTORICAL_PARITY')
            modes[mode] = times
        cold = {m:max(modes['static'][m],modes['rolling'][m]) for m in groups}
        result[py] = {'inventory':inv,'groups':groups,'warm_ms':warm,'cold_ms':cold}
    return result


def fresh_plan(history, inventory, groups, **kwargs):
    """Historical discovery may only be extended by new modules, not rewritten."""
    old = history['groups']
    prior_keys = set(history['inventory'])
    require(all(groups.get(m) == keys for m,keys in old.items()) and [k for k in inventory if k in prior_keys] == history['inventory'], 'FRESH_DISCOVERY_DRIFT')
    warm = {m:history['warm_ms'].get(m,1000) for m in groups}
    cold = {m:history['cold_ms'].get(m,1000) for m in groups}
    return plan(inventory,groups,warm,cold,**kwargs)
