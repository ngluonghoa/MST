"""Offline advisory profiling of sealed, same-attempt CI shard receipts.

Does not grant acceptance. Caller supplies independently verified source identity
and the source checkout's historical timing weights, not the candidate weights.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path

from scripts import mst_ci_shard_benchmark as bench
from scripts import mst_ci_shard_shadow as shadow


def profile(receipts, identity, inventory, groups, historical_weights):
    outcomes = shadow.validate(inventory, groups, historical_weights, receipts, identity)
    timings = {}
    overhead = {}
    for part in bench.PARTS:
        receipt = receipts[part]
        seconds = receipt["test_seconds"]
        total = receipt["elapsed_seconds"]
        bench.require(isinstance(seconds, dict) and set(seconds) == set(receipt["selected"]),
                      "TIMING_INVENTORY")
        bench.require(type(total) in (int, float) and math.isfinite(total) and total >= 0,
                      "INVALID_SHARD_TIMING")
        for key, value in seconds.items():
            bench.require(type(value) in (int, float) and math.isfinite(value) and value >= 0,
                          "INVALID_TEST_TIMING")
            bench.require(key not in timings, "DUPLICATE_TEST_TIMING")
            timings[key] = value
        measured = math.fsum(seconds.values())
        tolerance = max(0.001, len(seconds) * 0.000001)
        bench.require(measured <= total + tolerance, "TIMING_EXCEEDS_SHARD")
        overhead[part] = max(0.0, total - measured)
    bench.require(set(timings) == set(outcomes), "INCOMPLETE_TIMING")
    weights = {name: max(1, math.ceil(math.fsum(timings[key] for key in keys) * 1000))
               for name, keys in groups.items()}
    projections = {}
    for count in (4, 6, 8):
        parts = tuple(str(i) for i in range(count))
        bins, loads = bench.plan(groups, weights, parts)
        projections[str(count)] = {"bins": bins, "loads_ms": loads}
    return {"identity": identity, "test_count": len(timings),
            "module_count": len(groups), "discovery_sha256": bench.digest(inventory),
            "outcomes_sha256": bench.digest(outcomes), "module_milliseconds": weights,
            "shard_unattributed_seconds": overhead, "projections": projections,
            "slowest_occurrences": [{"occurrence": key, "seconds": timings[key]}
                                    for key in sorted(timings, key=lambda k: (-timings[k], k))[:30]],
            "source_authenticity_independently_verified": False,
            "acceptance_authority": False, "runtime_shard_count_changed": False}


def read_profile(root, identity, inventory, groups, historical_weights):
    receipts = {}
    for part, folder in shadow.artifact_folders(root, identity, identity["python"]).items():
        receipt = json.loads((folder / "receipt.json").read_text())
        data = (folder / ".coverage").read_bytes()
        bench.require(hashlib.sha256(data).hexdigest() == receipt["coverage_sha256"], "COVERAGE_HASH")
        receipts[part] = receipt
    return profile(receipts, identity, inventory, groups, historical_weights)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact_root", type=Path)
    parser.add_argument("source_inventory", type=Path,
                        help="Independent source discovery JSON: identity, inventory, groups, historical_weights")
    args = parser.parse_args()
    source = json.loads(args.source_inventory.read_text())
    result = read_profile(args.artifact_root, source["identity"], source["inventory"],
                          source["groups"], source["historical_weights"])
    print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
