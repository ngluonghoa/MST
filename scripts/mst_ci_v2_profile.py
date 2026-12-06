"""Portable, pinned V2 timing inputs; not a regression or acceptance receipt."""
from hashlib import sha256
import argparse
import json
from pathlib import Path

VERSIONS = ('3.11', '3.12')
SCHEMA = 'mst.ci.v2.timing-profile.v1'


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def digest(value):
    return sha256(encoded(value)).hexdigest()


def unique(pairs):
    result = {}
    for k, v in pairs:
        require(k not in result, 'DUPLICATE_PROFILE_KEY')
        result[k] = v
    return result


def decode(data):
    return json.loads(data, object_pairs_hook=unique)


def historical_modules(manifest):
    pins = manifest['test_blob_pins']
    modules = sorted(p[len('tests/'):-3] for p in pins
                     if p.startswith('tests/test_') and p.endswith('.py') and '/' not in p[6:])
    require(bool(modules) and len(set(modules)) == len(modules), 'PROFILE_MODULE_PINS')
    return modules


def validate_weights(values, size):
    require(type(values) is list and len(values) == size and all(
        type(v) is int and 1 <= v <= 3600000 for v in values), 'PROFILE_WEIGHTS')


def build(history, manifest_bytes):
    manifest = decode(manifest_bytes)
    modules = historical_modules(manifest)
    require(set(history) == set(VERSIONS), 'PROFILE_VERSIONS')
    versions = {}
    for py in VERSIONS:
        h = history[py]
        groups, inventory = h['groups'], h['inventory']
        require(sorted(groups) == modules and digest(inventory) == manifest['inventory_sha256'], 'PROFILE_HISTORY')
        flat = [k for keys in groups.values() for k in keys]
        require(len(flat) == len(set(flat)) == len(inventory) == len(set(inventory)) and set(flat) == set(inventory), 'PROFILE_HISTORY_PARTITION')
        for kind in ('warm_ms', 'cold_ms'):
            require(set(h[kind]) == set(modules), 'PROFILE_WEIGHT_MODULES')
        warm, cold = ([h[k][m] for m in modules] for k in ('warm_ms', 'cold_ms'))
        validate_weights(warm, len(modules)); validate_weights(cold, len(modules))
        versions[py] = {'groups_sha256': digest(groups), 'warm_ms': warm, 'cold_ms': cold}
    return {'schema': SCHEMA, 'manifest_sha256': sha256(manifest_bytes).hexdigest(),
            'source_tree': manifest['source_tree'], 'inventory_sha256': manifest['inventory_sha256'],
            'module_count': len(modules), 'versions': versions,
            'acceptance_authority': False, 'dispatch_authority': False}


def restore(profile_bytes, expected_sha256, manifest_bytes, source_tree, version, inventory, groups):
    """Rebuild historical timing inputs for fresh discovery; reject source/identity drift.

    The caller must separately verify actual Git fixture blobs and the checked-out
    source tree. Historical timings never establish current test or coverage results.
    """
    require(sha256(profile_bytes).hexdigest() == expected_sha256, 'PROFILE_PIN')
    p, manifest = decode(profile_bytes), decode(manifest_bytes)
    require(set(p) == {'schema', 'manifest_sha256', 'source_tree', 'inventory_sha256', 'module_count', 'versions', 'acceptance_authority', 'dispatch_authority'}, 'PROFILE_FIELDS')
    require(p['schema'] == SCHEMA and p['manifest_sha256'] == sha256(manifest_bytes).hexdigest() and p['inventory_sha256'] == manifest['inventory_sha256'] and p['source_tree'] == manifest['source_tree'] == source_tree and p['acceptance_authority'] is False and p['dispatch_authority'] is False, 'PROFILE_IDENTITY')
    modules = historical_modules(manifest)
    require(type(p['module_count']) is int and p['module_count'] == len(modules) and set(p['versions']) == set(VERSIONS) and version in VERSIONS, 'PROFILE_VERSIONS')
    require(set(modules) <= set(groups), 'PROFILE_DISCOVERY')
    flat = [k for keys in groups.values() for k in keys]
    require(len(flat) == len(set(flat)) == len(inventory) == len(set(inventory)) and set(flat) == set(inventory), 'PROFILE_DISCOVERY_PARTITION')
    old = {m: groups[m] for m in modules}
    old_keys = {k for keys in old.values() for k in keys}
    historical_inventory = [k for k in inventory if k in old_keys]
    require(digest(historical_inventory) == p['inventory_sha256'], 'PROFILE_DISCOVERY')
    for v in p['versions'].values():
        require(set(v) == {'groups_sha256', 'warm_ms', 'cold_ms'}, 'PROFILE_VERSION_FIELDS')
        validate_weights(v['warm_ms'], len(modules)); validate_weights(v['cold_ms'], len(modules))
    v = p['versions'][version]
    require(digest(old) == v['groups_sha256'], 'PROFILE_GROUPS')
    return {'inventory': historical_inventory, 'groups': old,
            'warm_ms': dict(zip(modules, v['warm_ms'])), 'cold_ms': dict(zip(modules, v['cold_ms']))}


def main():
    from scripts.mst_ci_v2_replay import replay
    from scripts.mst_ci_v2_worker import MANIFEST, MANIFEST_BLOB, git
    p = argparse.ArgumentParser()
    p.add_argument('artifacts', type=Path)
    p.add_argument('output', type=Path)
    args = p.parse_args()
    require(git('hash-object', str(MANIFEST)) == MANIFEST_BLOB, 'MANIFEST_BLOB')
    raw = MANIFEST.read_bytes()
    data = encoded(build(replay(args.artifacts, decode(raw)), raw)) + b'\n'
    with args.output.open('xb') as f:
        f.write(data)
    print('MST_V2_TIMING_PROFILE ' + json.dumps({'sha256': sha256(data).hexdigest(), 'acceptance_authority': False}, sort_keys=True))


if __name__ == '__main__':
    main()
