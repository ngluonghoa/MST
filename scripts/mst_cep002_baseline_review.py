"""Independent native baseline archive review. Operator Docs attestations stay explicit."""
from hashlib import sha256
from io import BytesIO
import json
import re
import zipfile

from scripts.mst_cep002_incremental import canonical, load_baseline, require, unique

DOCS = frozenset(("charter", "specification", "traceability", "handoff"))
HEX64 = re.compile(r"[0-9a-f]{64}")
HEX40 = re.compile(r"[0-9a-f]{40}")
WORKFLOW = ".github/workflows/mst-cep002-incremental-candidate.yml"
BRANCH = "engineering/mst-cep002-incremental-g60"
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
            and run.get("head_branch") == BRANCH and run.get("path") == WORKFLOW
            and run.get("event") == "push" and run.get("status") == "completed"
            and run.get("conclusion") == "success", "BASELINE_NATIVE_RUN")
    commit = get("/commits/" + checkout)
    require(commit.get("sha") == checkout and commit["commit"]["tree"]["sha"] == tree,
            "BASELINE_NATIVE_TREE")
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
