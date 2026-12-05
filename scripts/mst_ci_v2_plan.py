"""Diagnostic fixture-affinity / runner-capacity planner. No CI dispatch authority."""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path

PREFIX = "test_synthetic_benchmark_"
COHORTS = tuple(tuple(PREFIX + n for n in names.split()) for names in (
    "bundle1100 bundle1101 bundle1102 bundle1103 bundle1104 bundle1105 bundle1106",
    "bundle1107 bundle1108 detail1119 detail1120 detail1125 detail1126",
    "archive1114 archive1115 archive1116", "archive1117 archive1118",
    "detail1127 detail1128", "marks1062 marks1067",
    "regime1090 regime1091 regime1092 regime1093 regime1095",
))


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                             allow_nan=False).encode()).hexdigest()


def fixture_guard(root, pins, cohorts=COHORTS):
    """Verify pinned Git blob identities using Git, without a separate SHA-1 primitive."""
    import re
    import subprocess
    required = {"tests/" + m + ".py" for cohort in cohorts for m in cohort}
    require(required <= set(pins), "FIXTURE_PIN_MISSING")
    base = Path(root).resolve()
    paths = []
    for path, expected in sorted(pins.items()):
        p = base / path
        require(path.startswith("tests/") and ".." not in Path(path).parts
                and p.resolve() == p and p.is_relative_to(base / "tests")
                and p.is_file() and not p.is_symlink()
                and not any(c in str(p) for c in "\r\n\0"), "FIXTURE_PATH")
        require(type(expected) is str and re.fullmatch(r"[0-9a-f]{40}", expected), "FIXTURE_PIN_FORMAT")
        paths.append((path, p, expected))
    if paths:
        result = subprocess.run(["git", "hash-object", "--no-filters", "--stdin-paths"],
                                input="".join(str(p) + "\n" for _, p, _ in paths),
                                text=True, capture_output=True, check=True)
        actual = result.stdout.splitlines()
        require(len(actual) == len(paths), "FIXTURE_HASH_COUNT")
        for (path, _, expected), found in zip(paths, actual):
            require(found == expected, "FIXTURE_SOURCE_DRIFT:" + path)


def units_for(groups, cohorts):
    require(type(groups) is dict and groups and all(type(m) is str and m and
            type(v) is list and v and all(type(k) is str for k in v) for m, v in groups.items()),
            "GROUPS_INVALID")
    occurrences = [k for ids in groups.values() for k in ids]
    require(len(occurrences) == len(set(occurrences)), "DUPLICATE_OCCURRENCE")
    used = set()
    units = []
    for cohort in cohorts:
        require(len(cohort) >= 2 and len(set(cohort)) == len(cohort)
                and set(cohort) <= groups.keys() and not used.intersection(cohort), "COHORT_PARTITION")
        used.update(cohort)
        units.append(tuple(sorted(cohort)))
    units.extend((m,) for m in sorted(groups.keys() - used))
    return units


def plan(inventory, groups, warm_ms, cold_ms, *, cohorts=COHORTS, shards=4, workers=1):
    """Deterministic two-scenario robust LPT; units never split across workers."""
    require(type(shards) is int and shards in (4, 6, 8) and type(workers) is int
            and workers in (1, 2), "CAPACITY_SHAPE")
    units = units_for(groups, cohorts)
    flat = [k for ids in groups.values() for k in ids]
    require(type(inventory) is list and len(inventory) == len(set(inventory)) == len(flat)
            and set(inventory) == set(flat), "DISCOVERY_PARTITION")
    for weights in (warm_ms, cold_ms):
        require(type(weights) is dict and set(weights) == set(groups) and all(
            type(w) is int and 1 <= w <= 3600000 for w in weights.values()), "WEIGHT_PARTITION")
    lanes = shards * workers
    require(len(units) >= lanes, "EMPTY_LANE")
    warm = {u: sum(warm_ms[m] for m in u) for u in units}
    cold = {u: sum(cold_ms[m] for m in u) for u in units}
    # Search normalized integer mixed scenarios without float ordering instability.
    sw, sc = sum(warm.values()), sum(cold.values())
    best = None
    for mix in range(11):
        cost = {u: (10-mix)*warm[u]*sc + mix*cold[u]*sw for u in units}
        loads = [0] * lanes
        bins = [[] for _ in range(lanes)]
        for u in sorted(units, key=lambda u: (-cost[u], u)):
            i = min(range(lanes), key=lambda j: (loads[j], j))
            bins[i].extend(u)
            loads[i] += cost[u]
        if not all(bins):
            continue
        w = [sum(warm_ms[m] for m in b) for b in bins]
        c = [sum(cold_ms[m] for m in b) for b in bins]
        # Normalize against scenario totals; preserve worst-scenario balance.
        score = (max(max(w)*sc, max(c)*sw), max(c), max(w), mix)
        if best is None or score < best[0]:
            best = score, bins, w, c, mix
    require(best is not None, "EMPTY_LANE")
    _, bins, w, c, mix = best
    all_modules = [m for b in bins for m in b]
    require(len(all_modules) == len(set(all_modules)) == len(groups)
            and set(all_modules) == set(groups), "MODULE_PARTITION")
    owner = {m: i for i,b in enumerate(bins) for m in b}
    require(all(len({owner[m] for m in u}) == 1 for u in units), "COHORT_SPLIT")
    selected = []
    for b in bins:
        ids = {k for m in b for k in groups[m]}
        selected.append([k for k in inventory if k in ids])
    require(sum(map(len, selected)) == len(inventory) and all(selected), "LANE_PARTITION")
    # A lane is an isolated process, not a runner allocation. No assumed CPU throughput.
    return {"schema": "mst.ci.v2.plan.diagnostic.v1", "inventory_sha256": digest(inventory),
            "groups_sha256": digest(groups), "weights_sha256": digest([warm_ms,cold_ms]),
            "cohorts_sha256": digest(cohorts), "shards": shards, "workers": workers,
            "bins": bins, "selected": selected, "warm_ms": w, "cold_ms": c, "mix": mix,
            "dispatch_authority": False, "acceptance_authority": False}


def verify(received, *args, **kwargs):
    expected = plan(*args, **kwargs)
    require(received == expected, "PLAN_REBUILD_DRIFT")
    return expected


def modeled_span(job_ms, slots, overhead_ms=15000):
    """Advisory identical-slot model, not a prediction of GitHub queue time."""
    require(type(slots) is int and slots > 0 and type(overhead_ms) is int and overhead_ms >= 0
            and job_ms and all(type(x) is int and x > 0 for x in job_ms), "RUNNER_MODEL")
    loads = [0] * min(slots, len(job_ms))
    for cost in sorted(job_ms, reverse=True):
        i = min(range(len(loads)), key=lambda j: (loads[j], j))
        loads[i] += cost + overhead_ms
    return max(loads)


def choose_capacity(candidates, available_slots, *, minimum_gain_bps=500):
    """Both Python versions must be represented in each candidate's job list."""
    require(set(candidates) <= {4,6,8} and 4 in candidates and type(minimum_gain_bps) is int
            and 0 <= minimum_gain_bps < 10000, "CAPACITY_CANDIDATES")
    require(all(type(n) is int and len(v) == 2*n and all(type(x) is int and x > 0 for x in v)
                for n,v in candidates.items()), "CAPACITY_JOB_INVENTORY")
    if available_slots is None or available_slots == 0:
        return {"shards": 4, "reason": "UNKNOWN_OR_BUSY_CAPACITY", "dispatch_authority": False}
    require(type(available_slots) is int and available_slots > 0, "RUNNER_CAPACITY")
    spans = {n: modeled_span(v, available_slots) for n,v in candidates.items()}
    best = min(spans, key=lambda n: (spans[n], n))
    chosen = best if spans[best]*10000 <= spans[4]*(10000-minimum_gain_bps) else 4
    return {"shards": chosen, "modeled_ms": spans, "reason": "MODEL_ONLY", "dispatch_authority": False}
