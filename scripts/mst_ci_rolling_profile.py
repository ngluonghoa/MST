"""Advisory rolling timing weights; never a CI or acceptance authority."""
import re


def _require(condition, reason):
    if not condition:
        raise ValueError(reason)


def _weights(value):
    _require(isinstance(value, dict) and all(
        isinstance(k, str) and k and type(v) is int and v > 0
        for k, v in value.items()), "INVALID_WEIGHTS")
    return value


def rolling_weights(version, modules, fallback, profiles, expected_identities):
    """Use up to five independently identified successful receipt profiles.

    The caller must establish source authenticity and successful run status.
    Missing module history uses the supplied baseline or the default 1000 ms.
    Profiles are oldest to newest, with no repeated run even across attempts.
    """
    _require(version in ("3.11", "3.12"), "INVALID_PYTHON")
    _require(isinstance(modules, (list, tuple)) and all(
        isinstance(m, str) and m for m in modules) and
        len(set(modules)) == len(modules), "INVALID_MODULES")
    _weights(fallback)
    _require(isinstance(profiles, (list, tuple)) and
             isinstance(expected_identities, (list, tuple)) and
             len(profiles) == len(expected_identities) <= 5, "INVALID_WINDOW")
    seen = set()
    samples = {m: [] for m in modules}
    for profile, expected in zip(profiles, expected_identities):
        _require(isinstance(profile, dict) and isinstance(expected, dict) and
                 profile.get("identity") == expected, "PROFILE_IDENTITY")
        _require(expected.get("python") == version and all(
            isinstance(expected.get(k), str) and re.fullmatch(r"[0-9a-f]{40}", expected[k])
            for k in ("sha", "tree")) and all(
            isinstance(expected.get(k), str) and re.fullmatch(r"[1-9][0-9]*", expected[k])
            for k in ("run", "attempt")), "INVALID_IDENTITY")
        run = int(expected["run"])
        _require(run not in seen and (not seen or run > max(seen)), "RUN_ORDER_OR_DUPLICATE")
        seen.add(run)
        weights = _weights(profile.get("module_milliseconds"))
        for module in samples.keys() & weights.keys():
            samples[module].append(weights[module])
    # Integer ceiling for even medians avoids rounding down estimated work.
    result = {}
    for module, values in sorted(samples.items()):
        if values:
            ordered = sorted(values)
            mid = len(ordered) // 2
            result[module] = (ordered[mid] if len(ordered) % 2 else
                              (ordered[mid - 1] + ordered[mid] + 1) // 2)
        else:
            result[module] = fallback.get(module, 1000)
    return {"python": version, "module_milliseconds": result,
            "sample_counts": {m: len(v) for m, v in sorted(samples.items())},
            "source_runs": [i["run"] for i in expected_identities],
            "source_authenticity_independently_verified": False,
            "acceptance_authority": False, "runtime_shard_count_changed": False}
