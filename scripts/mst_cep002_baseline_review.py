"""Independent native baseline archive review. Operator Docs attestations stay explicit."""
from hashlib import sha256
from io import BytesIO
import json
import re
import zipfile

from scripts.mst_cep002_incremental import (canonical, load_baseline, require, unique,
                                           incremental_candidate)
from scripts.mst_cep002_batch import ledger_snapshot, verify, native_review
from scripts.mst_cep002_hosted import full_audit

DOCS = frozenset(("charter", "specification", "traceability", "handoff"))
HEX64 = re.compile(r"[0-9a-f]{64}")
HEX40 = re.compile(r"[0-9a-f]{40}")
WORKFLOW = ".github/workflows/mst-cep002-incremental-candidate.yml"
BRANCH = "engineering/mst-cep002-incremental-g60"
WORKFLOW_BLOB = "511ed842e20969885240af6b92552303f6ebe7bf"
V2_REFRESH_BRANCH = "engineering/mst-cep002-v2-baseline-g60"
V2_REFRESH_WORKFLOW_BLOB = "fc6d1fb9af1d801021b32b6f9aec63aceddc6857"
G61_REFRESH_BRANCH = "engineering/mst-cep002-v2-baseline-g61"
G61_REFRESH_WORKFLOW_BLOB = "ce5604493daa13f95d9bf7f48cb9a0e75725a950"
G68_REFRESH_BRANCH = "engineering/mst-cep002-v2-baseline-g68"
G68_REFRESH_WORKFLOW_BLOB = "dffe1ac8d7c834204e6454b35e5cc7f28968dca8"
G77_REFRESH_BRANCH = "engineering/mst-cep002-v2-baseline-g77"
G77_REFRESH_WORKFLOW_BLOB = "c852f77456ed65b4cd95ed2e2f404c9938ccd2b9"
BASELINE_ROUTES = {BRANCH: WORKFLOW_BLOB, V2_REFRESH_BRANCH: V2_REFRESH_WORKFLOW_BLOB,
                   G61_REFRESH_BRANCH: G61_REFRESH_WORKFLOW_BLOB,
                   G68_REFRESH_BRANCH: G68_REFRESH_WORKFLOW_BLOB,
                   G77_REFRESH_BRANCH: G77_REFRESH_WORKFLOW_BLOB}
MAX_ARCHIVE = 32 * 1024 * 1024
MAX_UNPACKED = 64 * 1024 * 1024


def verify_docs(docs):
    """Operator supplies actual independently re-read revision and acceptance evidence."""
    require(isinstance(docs, dict) and set(docs) == DOCS, "BASELINE_DOC_SET")
    for row in docs.values():
        require(isinstance(row, dict) and set(row) == {"revision", "acceptance_sha256"}
                and isinstance(row["revision"], str) and bool(row["revision"].strip())
                and isinstance(row["acceptance_sha256"], str)
                and HEX64.fullmatch(row["acceptance_sha256"]) is not None,
                "BASELINE_DOC_READBACK")
    require(len({row["acceptance_sha256"] for row in docs.values()}) == 1,
            "BASELINE_DOC_ACCEPTANCE_MISMATCH")


def review_archive(get, archive, artifact_id, run_id, attempt, checkout, tree,
                   issue, verifier_sha, docs, reconciliation):
    """Return review candidate bytes; do not authorize own evidence or checkpoint."""
    require(all(type(x) is int and x > 0 for x in (artifact_id, run_id, attempt, issue))
            and HEX40.fullmatch(checkout) is not None and HEX40.fullmatch(tree) is not None,
            "BASELINE_REVIEW_IDENTITY")
    verify_docs(docs)
    require(isinstance(reconciliation, str) and bool(reconciliation.strip()),
            "BASELINE_OPERATOR_RECONCILIATION")
    run = get("/actions/runs/" + str(run_id))
    require(run.get("id") == run_id and type(run.get("run_attempt")) is int
            and run["run_attempt"] == attempt and run.get("head_sha") == checkout
            and run.get("head_branch") in BASELINE_ROUTES and run.get("path") == WORKFLOW
            and run.get("event") == "push" and run.get("status") == "completed"
            and run.get("conclusion") == "success", "BASELINE_NATIVE_RUN")
    commit = get("/commits/" + checkout)
    require(commit.get("sha") == checkout and commit["commit"]["tree"]["sha"] == tree,
            "BASELINE_NATIVE_TREE")
    require(get("/contents/" + WORKFLOW + "?ref=" + checkout).get("sha") == BASELINE_ROUTES[run["head_branch"]],
            "BASELINE_NATIVE_WORKFLOW")
    jobs = get(f"/actions/runs/{run_id}/jobs?filter=latest&per_page=100")
    expected = {"tests (3.11)", "tests (3.12)", "baseline"}
    rows = jobs["jobs"]
    require(jobs["total_count"] == len(rows) == len(expected)
            and {j["name"] for j in rows} == expected
            and len({j["id"] for j in rows}) == len(rows)
            and all(type(j["id"]) is int and j["id"] > 0
                    and j.get("run_id") == run_id and j.get("head_sha") == checkout
                    and type(j.get("run_attempt")) is int and j["run_attempt"] == attempt
                    and j.get("status") == "completed" and j.get("conclusion") == "success"
                    for j in rows), "BASELINE_NATIVE_JOBS")
    ids = {j["id"] for j in rows}
    matches = {}
    for page in range(1, 101):
        checks = get(f"/commits/{checkout}/check-runs?filter=all&per_page=100&page={page}")["check_runs"]
        require(isinstance(checks, list) and len(checks) <= 100, "BASELINE_NATIVE_CHECK_PAGE")
        for check in checks:
            if check.get("id") in ids:
                require(check["id"] not in matches, "BASELINE_DUPLICATE_CHECK")
                matches[check["id"]] = check
        if len(checks) < 100 or len(matches) == len(ids):
            break
    for job in rows:
        check = matches.get(job["id"], {})
        target = f"https://github.com/ngluonghoa/MST/actions/runs/{run_id}/job/{job['id']}"
        require(check.get("name") == job["name"] and check.get("head_sha") == checkout
                and check.get("status") == "completed" and check.get("conclusion") == "success"
                and check.get("app", {}).get("slug") == "github-actions"
                and check.get("details_url") == target, "BASELINE_NATIVE_CHECK")
    artifact = get("/actions/artifacts/" + str(artifact_id))
    archive_hash = sha256(archive).hexdigest()
    require(artifact.get("id") == artifact_id and artifact.get("expired") is False
            and artifact.get("name") == f"mst-cep002-baseline-candidate-{run_id}-{attempt}"
            and artifact.get("digest") == "sha256:" + archive_hash
            and artifact["workflow_run"]["id"] == run_id
            and artifact["workflow_run"]["head_sha"] == checkout,
            "BASELINE_NATIVE_ARTIFACT")
    require(len(archive) <= MAX_ARCHIVE, "BASELINE_ARCHIVE_SIZE")
    with zipfile.ZipFile(BytesIO(archive)) as z:
        require(len(z.infolist()) == 2 and set(z.namelist()) == {"baseline.json", "evidence.json"}
                and sum(x.file_size for x in z.infolist()) <= MAX_UNPACKED
                and z.testzip() is None, "BASELINE_ARCHIVE_CONTENTS")
        raw = z.read("baseline.json")
        evidence = json.loads(z.read("evidence.json"), object_pairs_hook=unique)
    pin = sha256(raw).hexdigest()
    baseline, _ = load_baseline(raw, pin, issue, verifier_sha)
    require(evidence["checkout"] == checkout and evidence["tree"] == tree
            and evidence["run"] == str(run_id) and evidence["attempt"] == str(attempt)
            and evidence["verifier"] == verifier_sha and evidence["baseline_sha256"] == pin
            and evidence["report"] == baseline["report"]
            and evidence["commit_count"] == len(baseline["commits"])
            and evidence["workflow_count"] == len(baseline["workflows"])
            and evidence["acceptance_authority"] is False, "BASELINE_ARTIFACT_IDENTITY")
    return raw, canonical({"schema": "mst.cep002.baseline.review.candidate.v1",
                          "baseline_sha256": pin, "verifier_sha": verifier_sha,
                          "issue": issue, "run": run_id, "attempt": attempt,
                          "checkout": checkout, "tree": tree, "artifact_id": artifact_id,
                          "archive_sha256": archive_hash, "docs_operator_readback": docs,
                          "operator_reconciliation": reconciliation,
                          "ledger_fingerprint": baseline["report"]["ledger_fingerprint"],
                          "main_sha": baseline["report"]["main_sha"],
                          "acceptance_authority": False,
                          "incremental_baseline_authorized": False})


REVIEW_FIELDS = {"schema", "baseline_sha256", "verifier_sha", "issue", "run", "attempt",
                 "checkout", "tree", "artifact_id", "archive_sha256", "docs_operator_readback",
                 "operator_reconciliation", "ledger_fingerprint", "main_sha",
                 "acceptance_authority", "incremental_baseline_authorized"}


def reviewed_incremental_candidate(get, issue, baseline_bytes, reviewed_bytes, protected_review_pin,
                                   verifier_sha, snapshot=ledger_snapshot, verifier=verify,
                                   review=native_review):
    """Consume review bytes only against a separately established protected pin.

    No pin is active in this candidate. The future caller must obtain the pin
    from accepted protected source, not calculate it from untrusted input.
    Invalid or missing review falls back to the original full live verifier.
    """
    try:
        require(isinstance(protected_review_pin, str)
                and HEX64.fullmatch(protected_review_pin) is not None
                and sha256(reviewed_bytes).hexdigest() == protected_review_pin,
                "BASELINE_PROTECTED_REVIEW_PIN")
        r = json.loads(reviewed_bytes, object_pairs_hook=unique)
        require(set(r) == REVIEW_FIELDS and r["schema"] == "mst.cep002.baseline.review.candidate.v1"
                and type(r["issue"]) is int and r["issue"] == issue
                and r["verifier_sha"] == verifier_sha
                and r["acceptance_authority"] is False
                and r["incremental_baseline_authorized"] is False
                and all(type(r[k]) is int and r[k] > 0 for k in ("run", "attempt", "artifact_id"))
                and all(isinstance(r[k], str) and HEX40.fullmatch(r[k]) is not None
                        for k in ("checkout", "tree", "main_sha"))
                and isinstance(r["archive_sha256"], str) and HEX64.fullmatch(r["archive_sha256"]) is not None
                and isinstance(r["operator_reconciliation"], str) and bool(r["operator_reconciliation"].strip()),
                "BASELINE_REVIEW_BINDING")
        verify_docs(r["docs_operator_readback"])
        b, _ = load_baseline(baseline_bytes, r["baseline_sha256"], issue, verifier_sha)
        require(b["report"]["ledger_fingerprint"] == r["ledger_fingerprint"]
                and b["report"]["main_sha"] == r["main_sha"], "BASELINE_REVIEW_SNAPSHOT")
    except (ValueError, KeyError, TypeError, OSError, AttributeError) as exc:
        result = full_audit(get, issue, snapshot, verifier, review)
        return {**result, "audit_mode": "FULL_LIVE_GITHUB_FALLBACK",
                "fallback_reason": str(exc), "all_mutable_receipt_checks_live": True}
    return incremental_candidate(get, issue, baseline_bytes, r["baseline_sha256"],
                                 verifier_sha, snapshot, verifier, review)
