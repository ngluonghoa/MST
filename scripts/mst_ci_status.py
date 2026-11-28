"""MST main-only status and PR-only read-only diagnostic. Not release authority."""
import json
import os
import re
import subprocess
import sys

from scripts.mst_cep002_batch import REPO, STATUS_CONTEXT, main_status, successful_run, sha


def _validate_env(env, event):
    if (env.get("GITHUB_REPOSITORY") != REPO
            or env.get("GITHUB_EVENT_NAME") != event
            or env.get("GITHUB_API_URL") != "https://api.github.com"
            or env.get("GITHUB_SERVER_URL") != "https://github.com"):
        raise ValueError("MST_CI_WRONG_GITHUB_CONTEXT")
    token = env.get("GH_TOKEN", "")
    if not token or len(token) > 4096 or any(ord(c) <= 32 for c in token):
        raise ValueError("MST_CI_SCOPED_TOKEN_REQUIRED")


def gh_json(method, path, payload=None):
    # Fixed GitHub repository, no shell, no token in argv or logged response.
    if (method not in ("GET", "POST") or not isinstance(path, str)
            or not path.startswith("/") or path.startswith("//")
            or ".." in path or "://" in path or any(ord(c) < 32 for c in path)):
        raise ValueError("MST_CI_API_PATH")
    if method == "POST" and not re.fullmatch(r"/statuses/[a-f0-9]{40}", path):
        raise ValueError("MST_CI_POST_ONLY_EXACT_STATUS")
    args = ["gh", "api", "--hostname", "github.com", "--method", method, "repos/" + REPO + path]
    if payload is not None:
        args += ["--input", "-"]
    result = subprocess.run(args, input=json.dumps(payload) if payload is not None else None,
                            capture_output=True, text=True, check=False, timeout=30)
    if result.returncode:
        raise ValueError("MST_CI_GITHUB_REQUEST_FAILED")
    return json.loads(result.stdout)


def publish(env, send=gh_json):
    _validate_env(env, "push")
    commit = env.get("GITHUB_SHA")
    run_id = env.get("GITHUB_RUN_ID", "")
    if env.get("GITHUB_REF") != "refs/heads/main" or not sha(commit) or not re.fullmatch(r"[1-9][0-9]{0,17}", run_id):
        raise ValueError("MST_CI_EXACT_MAIN_PUSH_REQUIRED")
    target = f"https://github.com/{REPO}/actions/runs/{run_id}"
    payload = {"context": STATUS_CONTEXT, "state": "success",
               "description": "Main CI: Python, H2/H3, wheel and security passed", "target_url": target}
    reply = send("POST", "/statuses/" + commit, payload)
    if not isinstance(reply, dict) or any(reply.get(k) != payload[k] for k in ("context", "state", "target_url")):
        raise ValueError("MST_CI_STATUS_READBACK_MISMATCH")
    return {"kind": "MST_MAIN_CI_STATUS_ONLY", "main_sha": commit, "run_id": run_id,
            "target_url": target, "release_authorized": False}


def diagnose(env, get=None):
    _validate_env(env, "pull_request")
    if get is None:
        get = lambda path: gh_json("GET", path)
    commit = get("/branches/main")["commit"]["sha"]
    if not sha(commit):
        raise ValueError("MST_CI_MAIN_SHA")
    runs = get("/actions/runs?event=push&branch=main&per_page=100")["workflow_runs"]
    matching = [r for r in runs if r.get("head_sha") == commit and r.get("event") == "push"
                and r.get("head_branch") == "main" and r.get("path") == ".github/workflows/ci.yml"]
    if not matching:
        raise ValueError("MST_CI_MAIN_RUN_MISSING")
    run_id = matching[0]["id"]
    successful_run(get, run_id, "push", commit)
    main_status(get, commit, run_id)
    return {"kind": "MST_MAIN_CI_READ_ONLY_DIAGNOSTIC", "main_sha": commit,
            "run_id": run_id, "exact_evidence_verified": True, "release_authorized": False}


def main():
    try:
        if len(sys.argv) != 2 or sys.argv[1] not in ("publish", "diagnose"):
            raise ValueError("MST_CI_MODE")
        result = publish(os.environ) if sys.argv[1] == "publish" else diagnose(os.environ)
        print(json.dumps(result, sort_keys=True))
        return 0
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as error:
        print("MST_CI_UNVERIFIED " + type(error).__name__)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
