"""Synthetic CI evidence tests; no actual network or token use."""
import unittest
from scripts.mst_ci_status import publish, diagnose, gh_json
from scripts.mst_cep002_batch import STATUS_CONTEXT
from test_mst_cep002_batch import fixture


def env(event="push"):
    return {"GITHUB_REPOSITORY": "ngluonghoa/MST", "GITHUB_EVENT_NAME": event,
            "GITHUB_API_URL": "https://api.github.com", "GITHUB_SERVER_URL": "https://github.com",
            "GITHUB_REF": "refs/heads/main", "GITHUB_SHA": "a"*40, "GITHUB_RUN_ID": "123",
            "GH_TOKEN": "synthetic-only"}


class CIStatusTests(unittest.TestCase):
    def test_exact_status_no_release(self):
        calls = []
        def send(method, path, payload):
            calls.append((method, path, payload))
            return payload
        r = publish(env(), send)
        self.assertEqual(calls[0][0:2], ("POST", "/statuses/"+"a"*40))
        self.assertEqual(calls[0][2]["context"], STATUS_CONTEXT)
        self.assertEqual(r["target_url"], "https://github.com/ngluonghoa/MST/actions/runs/123")
        self.assertFalse(r["release_authorized"])
        self.assertNotIn("synthetic-only", repr(calls))

    def test_wrong_context_ref_sha_run_never_sends(self):
        for field, value in (("GITHUB_REPOSITORY", "other/repo"), ("GITHUB_EVENT_NAME", "pull_request"),
                             ("GITHUB_REF", "refs/heads/other"), ("GITHUB_SHA", "bad"),
                             ("GITHUB_RUN_ID", "0"), ("GITHUB_API_URL", "https://other.invalid"),
                             ("GH_TOKEN", "")):
            e = env()
            e[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                publish(e, lambda *args: self.fail("must not send"))

    def test_wrong_native_status_rejected(self):
        with self.assertRaisesRegex(ValueError, "READBACK_MISMATCH"):
            publish(env(), lambda *args: {"state": "success"})

    def test_transport_rejects_non_status_write_or_external_endpoint(self):
        for method, path in (("POST", "/issues/1"), ("GET", "//other.invalid"), ("DELETE", "/branches/main")):
            with self.assertRaises(ValueError):
                gh_json(method, path)

    def test_readonly_diagnosis_exact_run(self):
        state, data = fixture(1)
        r = state["records"][0]
        data["/actions/runs?event=push&branch=main&per_page=100"] = {
            "workflow_runs": [data[f"/actions/runs/{r['main_run']}"]]}
        result = diagnose(env("pull_request"), data.__getitem__)
        self.assertTrue(result["exact_evidence_verified"])
        self.assertFalse(result["release_authorized"])

    def test_readonly_diagnosis_wrong_event_or_missing_run(self):
        with self.assertRaises(ValueError):
            diagnose(env(), lambda _: self.fail("must not read"))
        state, data = fixture(1)
        data["/actions/runs?event=push&branch=main&per_page=100"] = {"workflow_runs": []}
        with self.assertRaisesRegex(ValueError, "RUN_MISSING"):
            diagnose(env("pull_request"), data.__getitem__)
