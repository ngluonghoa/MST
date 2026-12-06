"""V2 preflight compatibility choice; never catches execution or evidence failures."""
from pathlib import Path
import re
import subprocess

from scripts.mst_ci_v2_plan import require, fixture_guard
from scripts.mst_ci_v2_replay import load_json, hash_bytes
from scripts.mst_ci_v2_requalification import BASE, PATH, OLD, NEW, SOURCE, qualification_pins
from scripts.mst_ci_v2_worker import MANIFEST, MANIFEST_BLOB, git
from scripts.mst_ci_v2_utc_candidate import UTC_BASE, UTC_SOURCE, timing_source

PROFILE = Path("docs/MST_CI_V2_TIMING_PROFILE.json")
PROFILE_PIN = "25cf6210e80851f655319d6755b380291edcbea063dc22cf73ba1d3b39f954de"


def choose(source, pins, committed):
    """Only committed source or fixture evolution permits the full V1 route."""
    require(re.fullmatch(r"[0-9a-f]{40}", source), "MODE_SOURCE_ID")
    require(type(pins) is dict and pins.get(PATH) == OLD, "MODE_PINS")
    require(type(committed) is dict, "MODE_TREE")
    for path, value in pins.items():
        require(type(path) is str and path.startswith("tests/") and
                all(p not in ("", ".", "..") for p in path.split("/")) and
                not any(c in path for c in "\r\n\0") and
                type(value) is str and re.fullmatch(r"[0-9a-f]{40}", value), "MODE_PIN_FORMAT")
    expected = {**pins, PATH: NEW}
    drift = []
    for path, sha in sorted(expected.items()):
        entry = committed.get(path)
        if entry is not None:
            require(type(entry) is tuple and len(entry) == 3 and
                    entry[0] in ("100644", "100755") and entry[1] == "blob" and
                    re.fullmatch(r"[0-9a-f]{40}", entry[2]), "MODE_TREE_ENTRY")
        if entry is None or entry[2] != sha:
            drift.append(path)
    if source not in (SOURCE, UTC_SOURCE):
        return {"mode": "rolling", "reason": "COMMITTED_SOURCE_EVOLUTION", "fixture_drift": drift}
    if drift:
        return {"mode": "rolling", "reason": "COMMITTED_FIXTURE_EVOLUTION", "fixture_drift": drift}
    return {"mode": "hybrid", "reason": ("EXACT_UTC_QUALIFIED_CANDIDATE" if source == UTC_SOURCE else "EXACT_QUALIFIED_INPUT"), "fixture_drift": []}


def committed_tests():
    raw = subprocess.check_output(["git", "ls-tree", "-r", "-z", "HEAD", "--", "tests"])
    rows = {}
    for entry in raw.split(b"\0"):
        if not entry:
            continue
        meta, path = entry.decode("utf-8").split("\t", 1)
        require(path not in rows, "MODE_DUPLICATE_TREE_PATH")
        rows[path] = tuple(meta.split(" "))
    return rows


def preflight():
    require(not git("status", "--porcelain", "--untracked-files=no"), "MODE_TRACKED_DIRTY")
    require(not git("status", "--porcelain", "--untracked-files=all", "--", "src", "tests"),
            "MODE_SOURCE_OR_TEST_DIRTY")
    require(git("merge-base", BASE, "HEAD") == BASE, "MODE_ANCESTRY")
    for p in (MANIFEST, PROFILE):
        require(p.is_file() and not p.is_symlink(), "MODE_INPUT_FILE")
    require(git("hash-object", "--no-filters", str(MANIFEST)) == MANIFEST_BLOB, "MODE_MANIFEST_PIN")
    require(hash_bytes(PROFILE.read_bytes()) == PROFILE_PIN, "MODE_PROFILE_PIN")
    manifest = load_json(MANIFEST.read_bytes())
    require(manifest["source_tree"] == SOURCE, "MODE_MANIFEST_SOURCE")
    source = git("rev-parse", "HEAD:src")
    decision = choose(source, manifest["test_blob_pins"], committed_tests())
    if decision["mode"] == "hybrid":
        timing_tree = timing_source(source, manifest["source_tree"],
                                    requested=UTC_BASE if source == UTC_SOURCE else None,
                                    fixture_request=BASE, profile=PROFILE, git=git)
        pins = qualification_pins(manifest["test_blob_pins"], requested=BASE,
                                 source_tree=timing_tree, git=git)
        fixture_guard(Path.cwd(), pins)
    return {**decision, "sha": git("rev-parse", "HEAD"), "tree": git("rev-parse", "HEAD^{tree}"),
            "acceptance_authority": False}


def workflow_outputs(data, sha, tree):
    """Bind the worker and aggregate to the single exact compatibility decision."""
    require(type(data) is dict and data.get("acceptance_authority") is False
            and data.get("sha") == sha and data.get("tree") == tree, "V2_MODE_IDENTITY")
    routes = {("hybrid", "EXACT_UTC_QUALIFIED_CANDIDATE"): UTC_BASE,
              ("hybrid", "EXACT_QUALIFIED_INPUT"): "",
              ("rolling", "COMMITTED_SOURCE_EVOLUTION"): "",
              ("rolling", "COMMITTED_FIXTURE_EVOLUTION"): ""}
    key = (data.get("mode"), data.get("reason"))
    require(key in routes, "V2_MODE_ROUTE")
    return {"mode": key[0], "utc_base": routes[key]}


if __name__ == "__main__":
    import json
    print("MST_V2_MODE_CANDIDATE " + json.dumps(preflight(), sort_keys=True))
