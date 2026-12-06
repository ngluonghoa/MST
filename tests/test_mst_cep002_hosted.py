"""Hosted CLI optimization preserves full verifier and rejects drift."""
import unittest
from scripts.mst_cep002_hosted import BulkCommitRead, full_audit

A, B = "a" * 40, "b" * 40


def row(sha):
    return {"sha": sha, "parents": [], "commit": {"tree": {"sha": A}, "message": "test"}}


class HostedAuditTests(unittest.TestCase):
    def test_bulk_cache_immutable_only(self):
        calls = []
        def get(path):
            calls.append(path)
            if path == "/pulls/1":
                return {"merged": True, "commits": 2, "head": {"sha": B}}
            if path == "/pulls/1/commits?per_page=100":
                return [row(A), row(B)]
            return {"live": len(calls)}
        reader = BulkCommitRead(get)
        reader("/pulls/1")
        reader("/commits/" + A)["commit"]["message"] = "tampered"
        self.assertEqual(reader("/commits/" + A), row(A))
        self.assertEqual(reader.hits, 2)
        self.assertNotEqual(reader("/branches/main"), reader("/branches/main"))

    def test_bulk_bad_head_rejected(self):
        def get(path):
            if path == "/pulls/1":
                return {"merged": True, "commits": 2, "head": {"sha": B}}
            return [row(B), row(A)]
        with self.assertRaisesRegex(ValueError, "HOSTED_COMMIT_HEAD"):
            BulkCommitRead(get)("/pulls/1")

    def test_bulk_inventory_missing_duplicate_and_conflict_rejected(self):
        for rows in ([row(A)], [row(A), row(A)], [row(B), row(A)]):
            def get(path):
                return rows if "/commits?" in path else {
                    "merged": True, "commits": 2, "head": {"sha": B}}
            with self.subTest(rows=rows), self.assertRaisesRegex(ValueError, "HOSTED_COMMIT"):
                BulkCommitRead(get)("/pulls/1")
        def get(path):
            if path == "/commits/" + A:
                return row(A)
            if path == "/pulls/1":
                return {"merged": True, "commits": 2, "head": {"sha": B}}
            altered = row(A)
            altered["commit"]["message"] = "conflicting immutable evidence"
            return [altered, row(B)]
        reader = BulkCommitRead(get)
        reader("/commits/" + A)
        with self.assertRaisesRegex(ValueError, "HOSTED_COMMIT_CONFLICT"):
            reader("/pulls/1")
        self.assertEqual(reader("/commits/" + A), row(A))

    def test_all_mutable_evidence_paths_are_read_live(self):
        calls = []
        def get(path):
            calls.append(path)
            return {"revision": len(calls)}
        reader = BulkCommitRead(get)
        paths = ("/branches/main", "/issues/214", "/issues/214/comments",
                 "/actions/runs/1", "/actions/runs/1/jobs?filter=latest&per_page=100",
                 "/commits/" + A + "/status", "/commits/" + A + "/check-runs")
        for path in paths:
            self.assertNotEqual(reader(path), reader(path))
        self.assertEqual(reader.calls, 2 * len(paths))
        self.assertEqual(reader.hits, 0)

    def test_full_audit_uses_exact_snapshot_and_existing_verifier(self):
        state, records = {"native_activation": {}}, [{"checkpoint": 508}]
        events = []
        def snapshot(get, issue):
            self.assertEqual(issue, 214)
            events.append("snapshot")
            return state, list(records), {}
        def verify(get, supplied_state, supplied_records):
            self.assertEqual((supplied_state, supplied_records), (state, records))
            events.append("verify")
            return {"main_sha": A, "bcg": "PASS"}
        def review(evidence):
            events.append("review")
            return evidence
        report = full_audit(lambda p: {"commit": {"sha": A}}, 214, snapshot, verify, review)
        self.assertEqual(events, ["snapshot", "verify", "review", "snapshot"])
        self.assertEqual(len(report["ledger_fingerprint"]), 64)
        self.assertFalse(report["acceptance_authority"])
        self.assertFalse(report["incremental_baseline_authorized"])

    def test_full_live_no_authority(self):
        def get(path):
            self.assertEqual(path, "/branches/main")
            return {"commit": {"sha": A}}
        result = full_audit(get, 214, lambda g, i: ({"native_activation": {}}, [], {}),
                            lambda g, s, r: {"main_sha": A, "bcg": "PASS"}, lambda x: x)
        self.assertFalse(result["acceptance_authority"])
        self.assertFalse(result["incremental_baseline_authorized"])
        self.assertEqual(result["api_requests"], 2)

    def test_ledger_and_main_drift(self):
        states = iter([({"native_activation": {}}, [], {}), ({"native_activation": {}}, [1], {})])
        with self.assertRaisesRegex(ValueError, "HOSTED_LEDGER_CHANGED"):
            full_audit(lambda p: {"commit": {"sha": A}}, 214, lambda g, i: next(states),
                       lambda g, s, r: {"main_sha": A}, lambda x: x)
        heads = iter([A, B])
        with self.assertRaisesRegex(ValueError, "HOSTED_MAIN_CHANGED"):
            full_audit(lambda p: {"commit": {"sha": next(heads)}}, 214,
                       lambda g, i: ({"native_activation": {}}, [], {}),
                       lambda g, s, r: {"main_sha": A}, lambda x: x)

    def test_main_drift_before_verifier_snapshot_rejected(self):
        heads = iter([B, A])
        with self.assertRaisesRegex(ValueError, "HOSTED_MAIN_CHANGED"):
            full_audit(lambda p: {"commit": {"sha": next(heads)}}, 214,
                       lambda g, i: ({"native_activation": {}}, [], {}),
                       lambda g, s, r: {"main_sha": A}, lambda x: x)


class HostedWorkflowRouteTests(unittest.TestCase):
    def test_exact_owner_command_and_read_only_routes(self):
        from pathlib import Path
        workflow = (Path(__file__).resolve().parents[1] /
                    ".github/workflows/mst-cep002-hosted.yml").read_text()
        triggers = workflow.split("\non:\n", 1)[1].split("\npermissions:\n", 1)[0]
        self.assertEqual(triggers, """  workflow_dispatch:
    inputs:
      mode:
        description: 'Audit mode (full bypasses baseline reuse)'
        type: choice
        options: [incremental, full]
        default: incremental
        required: true
  issue_comment:
    types: [created]
  push:
    branches:
      - 'mst/cep002-hosted-v3'
""".rstrip("\n"))
        permission_block = workflow.split("\npermissions:\n", 1)[1].split("\njobs:\n", 1)[0]
        self.assertEqual(permission_block.splitlines(), [
            "  contents: read", "  issues: read", "  pull-requests: read",
            "  actions: read", "  checks: read", "  statuses: read"])
        job_guard = workflow.split("    if: >-\n", 1)[1].split("\n    runs-on:", 1)[0]
        self.assertEqual(job_guard, """      github.repository == 'ngluonghoa/MST' &&
      ((github.event_name == 'workflow_dispatch' && github.ref == 'refs/heads/main') ||
       (github.event_name == 'push' && github.ref == 'refs/heads/mst/cep002-hosted-v3') ||
       (github.event_name == 'issue_comment' && github.ref == 'refs/heads/main' &&
        github.event.action == 'created' && github.event.issue.number == 214 &&
        !github.event.issue.pull_request && github.event.issue.state == 'open' &&
        github.actor == 'ngluonghoa' && github.event.comment.user.login == 'ngluonghoa' &&
        github.event.comment.author_association == 'OWNER' &&
        github.event.comment.body == 'MST-CEP-002 AUDIT REQUEST'))""")
        self.assertIn("persist-credentials: false", workflow)
        self.assertIn("python -m scripts.mst_cep002_batch --issue 214 --hosted-full", workflow)
        self.assertIn("MST_AUDIT_MODE: ${{ github.event_name == 'issue_comment' && 'incremental' || github.event_name == 'workflow_dispatch' && inputs.mode || 'full' }}", workflow)
        self.assertIn("""          case "$MST_AUDIT_MODE" in
            incremental) python -m scripts.mst_cep002_runtime --issue 214 | tee mst-hosted-audit.json ;;
            full) python -m scripts.mst_cep002_batch --issue 214 --hosted-full | tee mst-hosted-audit.json ;;
            *) echo 'Unknown audit mode' >&2; exit 2 ;;
          esac""", workflow)
        self.assertIn("name: ${{ (github.event_name == 'issue_comment' || (github.event_name == 'workflow_dispatch' && inputs.mode == 'incremental')) && 'mst-cep002-audit' || 'mst-cep002-full-audit' }}-${{ github.run_id }}-${{ github.run_attempt }}", workflow)
        self.assertIn("ref: ${{ github.sha }}", workflow)
        self.assertNotIn("github.event.comment.body }}", workflow)
        self.assertNotIn("schedule:", workflow)
        self.assertNotIn("write\n", permission_block)

# Isolated native V2 fallback qualification: deliberate comment-only pinned fixture drift; never merge.
