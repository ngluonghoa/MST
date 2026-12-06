"""Candidate V2 aggregate: combine only independently verified coverage bytes."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import tempfile

from scripts.mst_ci_v2_plan import digest, require
from scripts.mst_ci_v2_replay import coverage_arcs
from scripts.mst_ci_v2_worker import read_mode
from scripts.mst_ci_shard_benchmark import coverage_signature
from scripts.mst_coverage_gate import gate


def combine_verified(blobs, expected_arcs, combined, *, config_file):
    """Verify the actual combined SQLite context-aware union, not just totals."""
    import coverage

    require(type(blobs) is tuple and bool(blobs) and all(type(b) is bytes for b in blobs),
            "V2_AGGREGATE_BYTES")
    require(not combined.exists() and not combined.is_symlink(), "V2_AGGREGATE_DEST")
    with tempfile.TemporaryDirectory(prefix="mst-v2-coverage-") as tmp:
        paths = []
        for lane, blob in enumerate(blobs):
            path = Path(tmp) / f".coverage.{lane}"
            path.write_bytes(blob)
            paths.append(str(path))
        cov = coverage.Coverage(config_file=str(config_file), data_file=str(combined.absolute()))
        cov.combine(data_paths=paths, strict=True, keep=True)
        cov.save()
    require(coverage_arcs(combined.read_bytes()) == expected_arcs, "V2_COMBINED_ARC_DRIFT")
    return cov


def verify(artifacts, root, mode, *, profile, profile_pin, combined, report):
    require(mode in ("rolling", "hybrid"), "V2_AGGREGATE_MODE")
    require(not report.exists() and not report.is_symlink(), "V2_AGGREGATE_REPORT_DEST")
    captured = []
    expected, outcomes, arcs, outer = read_mode(
        artifacts, mode, root, profile=profile, profile_pin=profile_pin,
        verified_coverage=captured.append)
    require(len(captured) == 1, "V2_AGGREGATE_CAPTURE")
    cov = combine_verified(captured[0], arcs, combined,
                           config_file=Path("scripts/mst_ci_shard_benchmark.coveragerc"))
    cov.json_report(outfile=str(report))
    doc = json.loads(report.read_text())
    coverage_signature(doc)
    floor = gate(doc)
    return {"identity": expected["identity"], "mode": mode, "test_count": len(outcomes),
            "discovery_sha256": digest(expected["inventory"]), "outcomes_sha256": digest(outcomes),
            "coverage_arcs": len(arcs), "coverage_sha256": digest(sorted(arcs)),
            "coverage_floor": floor, "outer_seconds": outer,
            "independent_discovery_verified": True, "acceptance_authority": False}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("artifacts", type=Path)
    p.add_argument("root", type=Path)
    p.add_argument("mode", choices=("rolling", "hybrid"))
    p.add_argument("--profile", type=Path, required=True)
    p.add_argument("--profile-pin", required=True)
    p.add_argument("--combined", type=Path, required=True)
    p.add_argument("--report", type=Path, required=True)
    a = p.parse_args()
    result = verify(a.artifacts, a.root, a.mode, profile=a.profile,
                    profile_pin=a.profile_pin, combined=a.combined, report=a.report)
    print("MST_V2_FOUNDATION_CANDIDATE " + json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
