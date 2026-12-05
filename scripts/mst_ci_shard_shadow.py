"""Independent discovery shadow QA; no official acceptance authority."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from scripts import mst_ci_shard_benchmark as bench
from scripts.mst_coverage_gate import gate


def validate(inventory, groups, weights, shards, identity):
    bench.require(bool(inventory) and len(inventory) == len(set(inventory)), "DISCOVERY_INVENTORY")
    flat = [k for keys in groups.values() for k in keys]
    bench.require(len(flat) == len(inventory) and set(flat) == set(inventory), "DISCOVERY_GROUPS")
    bins, _ = bench.plan(groups, weights)
    bench.require(set(shards) == set(bench.PARTS), "SHARD_SET")
    outcomes = {}
    for part in bench.PARTS:
        r = shards[part]
        bench.require(r["identity"] == identity and r["part"] == part, "SHARD_IDENTITY")
        bench.require(r["inventory"] == inventory and r["groups"] == groups
                      and r["bins"] == bins and r["plan_sha256"] == bench.digest([groups, bins]), "PLAN_DRIFT")
        keys = {k for module in bins[part] for k in groups[module]}
        selected = [k for k in inventory if k in keys]
        bench.require(bool(selected) and r["selected"] == selected
                      and set(r["outcomes"]) == keys, "SHARD_INVENTORY")
        bench.require(not outcomes.keys() & keys, "DUPLICATE_OUTCOME")
        for outcome in r["outcomes"].values():
            bench.require(isinstance(outcome, list) and len(outcome) == 2
                          and outcome[0] in ("PASS", "SKIP", "EXPECTED_FAILURE")
                          and isinstance(outcome[1], str)
                          and (outcome[0] != "PASS" or outcome[1] == ""), "NON_SUCCESS")
        outcomes.update(r["outcomes"])
    bench.require(set(outcomes) == set(inventory), "INCOMPLETE_DISCOVERY")
    return outcomes


def artifact_folders(root, identity, version):
    """Reject missing, extra, or non-regular artifact entries before decoding."""
    folders = {part: root / f"mst-shadow-{identity['run']}-{identity['attempt']}-{version}-{part}"
               for part in bench.PARTS}
    bench.require(root.is_dir() and not root.is_symlink()
                  and set(root.iterdir()) == set(folders.values()), "ARTIFACT_FOLDER_SET")
    for folder in folders.values():
        bench.require(folder.is_dir() and not folder.is_symlink()
                      and {p.name for p in folder.iterdir()} == {"receipt.json", ".coverage"},
                      "ARTIFACT_FILE_SET")
        for path in folder.iterdir():
            bench.require(path.is_file() and not path.is_symlink(), "ARTIFACT_FILE_TYPE")
    return folders


def verify(version, root):
    identity = bench.identity()
    bench.require(identity["python"] == version, "PYTHON_IDENTITY")
    inventory, groups = bench.discover()
    schedule = bench.scheduling_plan(inventory, groups, identity)
    weights = schedule["weights"]
    receipts, paths = {}, {}
    folders = artifact_folders(root, identity, version)
    for part, folder in folders.items():
        receipt = json.loads((folder / "receipt.json").read_text())
        data = folder / ".coverage"
        bench.require(hashlib.sha256(data.read_bytes()).hexdigest() == receipt["coverage_sha256"], "COVERAGE_HASH")
        bench.require(receipt.get("schedule") == bench.schedule_evidence(schedule)
                      and receipt.get("estimated_ms") == schedule["loads_ms"],
                      "SCHEDULE_RECEIPT_DRIFT")
        receipts[part], paths[part] = receipt, data
    outcomes = validate(list(inventory), groups, weights, receipts, identity)
    env = dict(os.environ, COVERAGE_FILE=".coverage-shadow")
    subprocess.run([sys.executable, "-m", "coverage", "combine", "--keep",
                    *(str(paths[p]) for p in bench.PARTS)], env=env, check=True)
    subprocess.run([sys.executable, "-m", "coverage", "json", "--data-file", ".coverage-shadow",
                    "-o", ".ci-coverage.json"], check=True)
    report = json.loads(Path(".ci-coverage.json").read_text())
    bench.coverage_signature(report)
    floor = gate(report)
    print("MST_SHARD_SHADOW " + json.dumps({
        "identity": identity, "test_count": len(outcomes),
        "discovery_sha256": bench.digest(list(inventory)), "outcomes_sha256": bench.digest(outcomes),
        "coverage_floor": floor, "independent_discovery_verified": True,
        "schedule": bench.schedule_evidence(schedule),
        "serial_equivalence_in_this_run": False, "acceptance_authority": False}, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: mst_ci_shard_shadow PYTHON ARTIFACT_ROOT")
    verify(sys.argv[1], Path(sys.argv[2]))
