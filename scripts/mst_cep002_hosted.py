"""Foreground full audit with immutable within-invocation commit evidence only."""
from copy import deepcopy
import hashlib
import json
import re
from scripts.mst_cep002_transport import retry_get


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=True, allow_nan=False).encode("ascii")).hexdigest()


class BulkCommitRead:
    def __init__(self, get):
        self.get = get
        self.commits = {}
        self.calls = 0
        self.hits = 0

    def request(self, path):
        def counted_get(request_path):
            self.calls += 1
            return self.get(request_path)
        return retry_get(counted_get, path)

    @staticmethod
    def fields(row):
        return {"sha": row["sha"], "parents": [{"sha": p["sha"]} for p in row["parents"]],
                "commit": {"tree": {"sha": row["commit"]["tree"]["sha"]},
                           "message": row["commit"]["message"]}}

    def __call__(self, path):
        match = re.fullmatch(r"/commits/([0-9a-f]{40})", path)
        if match:
            key = match[1]
            if key in self.commits:
                self.hits += 1
                return deepcopy(self.commits[key])
            value = self.request(path)
            if value["sha"] != key:
                raise ValueError("HOSTED_COMMIT_IDENTITY")
            self.commits[key] = self.fields(value)
            return deepcopy(self.commits[key])
        result = self.request(path)
        if (re.fullmatch(r"/pulls/[1-9][0-9]*", path) and result.get("merged") is True
                and type(result.get("commits")) is int and 1 < result["commits"] <= 100):
            rows = self.request(path + "/commits?per_page=100")
            if not isinstance(rows, list) or len(rows) != result["commits"]:
                raise ValueError("HOSTED_COMMIT_INVENTORY")
            staged = {}
            for row in rows:
                value = self.fields(row)
                key = value["sha"]
                if not re.fullmatch(r"[0-9a-f]{40}", key) or key in staged:
                    raise ValueError("HOSTED_COMMIT_INVENTORY")
                if key in self.commits and self.commits[key] != value:
                    raise ValueError("HOSTED_COMMIT_CONFLICT")
                staged[key] = value
            if rows[-1]["sha"] != result["head"]["sha"]:
                raise ValueError("HOSTED_COMMIT_HEAD")
            self.commits.update(staged)
        return result


def full_audit(get, issue, ledger_snapshot, verify, native_review):
    reader = BulkCommitRead(get)
    main_before = reader("/branches/main")["commit"]["sha"]
    initial = ledger_snapshot(reader, issue)
    state, records, _ = initial
    if "native_activation" not in state:
        raise ValueError("HOSTED_NATIVE_REQUIRED")
    fingerprint = digest(initial)
    evidence = native_review(verify(reader, state, records))
    if digest(ledger_snapshot(reader, issue)) != fingerprint:
        raise ValueError("HOSTED_LEDGER_CHANGED")
    if reader("/branches/main")["commit"]["sha"] != evidence["main_sha"] or main_before != evidence["main_sha"]:
        raise ValueError("HOSTED_MAIN_CHANGED")
    return {**evidence, "audit_mode": "FULL_LIVE_GITHUB",
            "ledger_fingerprint": fingerprint, "record_count": len(records),
            "api_requests": reader.calls, "immutable_commit_cache_hits": reader.hits,
            "incremental_baseline_authorized": False, "acceptance_authority": False}
