"""Offline multi-scenario balancing; historical timings are not runtime guarantees."""
from fractions import Fraction
from itertools import combinations
from scripts.mst_ci_v2_plan import COHORTS, digest, plan, require, units_for


def evaluate(bins, weights, units):
    loads = [sum(weights[m] for m in b) for b in bins]
    lower = max(Fraction(sum(weights.values()), len(bins)),
                max(sum(weights[m] for m in u) for u in units))
    return loads, Fraction(max(loads), lower)


def rebalance(inventory, groups, scenarios, *, holdout=None, cohorts=COHORTS,
              shards=4, workers=1):
    """Choose by worst normalized training load; never fit on holdout data."""
    require(type(scenarios) is dict and 2 <= len(scenarios) <= 8 and
            all(type(n) is str and n for n in scenarios), 'SCENARIO_SET')
    require(holdout is None or holdout in scenarios, 'HOLDOUT_UNKNOWN')
    names = sorted(n for n in scenarios if n != holdout)
    require(len(names) >= 2, 'TRAINING_SCENARIOS')
    for w in scenarios.values():
        require(type(w) is dict and set(w) == set(groups) and all(
            type(v) is int and 1 <= v <= 3600000 for v in w.values()), 'SCENARIO_WEIGHTS')
    units = units_for(groups, cohorts)
    training = [scenarios[n] for n in names]
    worst = {m: max(w[m] for w in training) for m in groups}
    candidates = [*training, worst]
    best = None
    for i, j in combinations(range(len(candidates)), 2):
        p = plan(inventory, groups, candidates[i], candidates[j], cohorts=cohorts,
                 shards=shards, workers=workers)
        scores = [evaluate(p['bins'], w, units)[1] for w in training]
        key = (max(scores), sum(scores), digest(p['bins']))
        if best is None or key < best[0]:
            best = key, p
    _, selected = best
    return {'schema': 'mst.ci.v2.rebalance.diagnostic.v1',
            'training_names': names, 'training_sha256': digest({n: scenarios[n] for n in names}),
            'holdout': holdout, 'plan': selected,
            'loads_ms': {n: evaluate(selected['bins'], scenarios[n], units)[0] for n in sorted(scenarios)},
            'scenario_sha256': digest(scenarios), 'dispatch_authority': False,
            'acceptance_authority': False}
