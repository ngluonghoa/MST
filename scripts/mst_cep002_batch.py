"""CEP-002 foreground, read-only batch evidence verifier. No scheduler or writes."""
import argparse
import json
import os
import re
from hashlib import sha256 as sha256_digest
from http.client import HTTPSConnection, HTTPException

REPO = "ngluonghoa/MST"
SCHEMA = "MST_CEP_002_V1"
WORKFLOW = ".github/workflows/ci.yml"
REQUIRED_JOBS = {"Contract, source-boundary and wheel checks",
                 "unittest (3.11)", "unittest (3.12)"}
# Only these already accepted pre-upgrade main SHAs may use three-job evidence.
LEGACY_MAIN_SHAS = frozenset((
    "dcb56917e083b179d17c9579a985fac35fe01b22",
    "9cb256ad18ae4b81d96d5a94d5deb9aafefac806",
    "e0dd5b89354ebe6cd97335c3977bb15ef3fac332",
    "00a1f360daab71e82b748faa48d4e6d75d02f5b9",
    "bdf0e54881efedeb6fefcf0f53a72ec5df8994a3",
    "f206283a81ed60c473f3a7da02440eb0d409fb56",
))
STATUS_CONTEXT = "mst/main-push-full-ci"
PUBLISH_JOB = "Publish independently readable main-push CI status (NO release)"
DIAGNOSTIC_JOB = "Read-only diagnosis of exact main-push CI"
SHA = re.compile(r"[0-9a-f]{40}")
FENCE = re.compile(r"```json\s*\n(.*?)\n```", re.S)
RECORD_FIELDS = {"checkpoint", "pr", "pr_run", "main_run", "merge", "handoff_receipt"}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def positive(value):
    return type(value) is int and value > 0


def sha(value):
    return isinstance(value, str) and SHA.fullmatch(value) is not None


def api(path):
    # Fixed repository, GET only; never send credentials to a caller-provided host.
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "MST-CEP-002"}
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = "Bearer " + token
    require(isinstance(path, str) and path.startswith("/") and not path.startswith("//")
            and not any(ch in path for ch in "\r\n"), "CEP002_API_PATH")
    connection = HTTPSConnection("api.github.com", timeout=30)
    try:
        connection.request("GET", "/repos/" + REPO + path, headers=headers)
        response = connection.getresponse()
        require(response.status == 200, "CEP002_GITHUB_HTTP_" + str(response.status))
        return json.load(response)
    finally:
        connection.close()


def fenced_json(body):
    matches = FENCE.findall(body)
    require(len(matches) == 1, "CEP002_EXPECT_ONE_JSON_BLOCK")
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, "CEP002_DUPLICATE_JSON_KEY")
            result[key] = value
        return result
    return json.loads(matches[0], object_pairs_hook=unique)


TURN_START = "MST-CEP-002 TURN START\n"
TURN_END = "MST-CEP-002 TURN END\n"
TURN_MINIMUM = 10
NATIVE_START = "MST-CEP-002 BATCH NATIVE START\n"
GROUP_RECEIPT = "MST-CEP-002 GROUP RECEIPT\n"
GROUP_FIELDS = (RECORD_FIELDS - {"checkpoint"}) | {"checkpoints", "short_scope_reason"}
ACTIVATION_FIELDS = {"batch_id", "start_completed", "governance_merge",
                     "governance_main_run", "approval"}


def native_activation(payload, state, records, turns):
    require(isinstance(payload, dict) and set(payload) == ACTIVATION_FIELDS
            and payload["batch_id"] == state["batch_id"]
            and type(payload["start_completed"]) is int
            and payload["start_completed"] == len(records)
            and sha(payload["governance_merge"])
            and positive(payload["governance_main_run"])
            and isinstance(payload["approval"], str) and bool(payload["approval"].strip())
            and (not turns or list(turns.values())[-1]["end"] is not None),
            "CEP002_NATIVE_ACTIVATION")
    require("native_activation" not in state, "CEP002_NATIVE_ALREADY_ACTIVE")
    if not turns:
        legacy_turn_prefix(state, records, complete=True)
    state["native_activation"] = payload


def group_items(record, first):
    items = record["checkpoints"]
    require(isinstance(items, list) and bool(items), "CEP002_EMPTY_GROUP")
    reason = record["short_scope_reason"]
    require((len(items) >= TURN_MINIMUM and reason is None)
            or (len(items) < TURN_MINIMUM and isinstance(reason, str)
                and bool(reason.strip())), "CEP002_GROUP_SCOPE")
    seen = set()
    for number, item in enumerate(items, first):
        require(isinstance(item, dict) and set(item) == {"checkpoint", "commit", "tests"}
                and type(item["checkpoint"]) is int and item["checkpoint"] == number
                and sha(item["commit"]) and item["commit"] not in seen
                and isinstance(item["tests"], list) and bool(item["tests"])
                and all(isinstance(t, str) and bool(t.strip()) for t in item["tests"]),
                "CEP002_GROUP_CHECKPOINT")
        seen.add(item["commit"])
    return items


# Owner-approved G61 historical reconciliation. The exception is confined to
# the original receipt, PR, ten immutable commit identities and original titles.
# Never generalize this to a second prefix convention.
G61_RECEIPT_ID = 7459784012
G61_RECORD_SHA256 = "79db1572660f070675968d179e0a75bff0cd321ef7259c40d693f91bd848817c"
G61_BATCH = "MST-508-001"
G61_PR = 363
G61_BASE = "ffbef8324830aeb4eda5509dd82fa3a235d71f61"
G61_HEAD = "c511c8bbf143615b652b1e14b60689cc04454158"
G61_COMMITS = (
    (1159, "faa2c2167bd5fd75d497cedabf630d0fab78ece3",
     "MST §1159: pin documented remote provider endpoints",
     "3a4d68897fd19b0a353434566c33460f67ad98a6"),
    (1160, "1ffea156229b94b0f1c45b43b21f2be977153d7a",
     "MST §1160: enforce provider-scoped HTTPS discovery URLs",
     "be659484555bbabcef54b8aa34ea6e8fd70a51a4"),
    (1161, "92a13662a5a77a5402a3989d5d0b249c1bf77278",
     "MST §1161: derive RFC9728 protected resource metadata candidates",
     "c95ad602b7d664b548deac09556f8da67a699ed9"),
    (1162, "a91bec3cb8f6b4dfbe5702ac50323bd284a47343",
     "MST §1162: reject ambiguous or oversized discovery JSON",
     "a049973e6aa236a0f49f829adc9c6ae768613815"),
    (1163, "97ce41f923963c2830da94af88e8993ca31415bd",
     "MST §1163: bind protected resource metadata to exact provider identity",
     "bfffb34da5826f5573e8e8aec5e30bc73f2bbc8d"),
    (1164, "e2fe607459e4272409a2ab65b763bd0c8e6ebfab",
     "MST §1164: derive bound OAuth and OIDC issuer discovery locations",
     "dbc4f9d96d126fb381ad2ec24632706f8db7a93d"),
    (1165, "35ee88be9355923f4d8c5985374871cdd1296c76",
     "MST §1165: validate issuer-bound authorization endpoint metadata",
     "d4727b74da980e80fe15f695469ebe58d36cdd09"),
    (1166, "1d61fecd8586a157a43486bb80211ef37a3d3c6b",
     "MST §1166: classify explicitly advertised PKCE registration and refresh capability",
     "0770e1781c3ca1f8132af2c4d8ad7259175853c4"),
    (1167, "508b6f94c823ee0154b473b9cf171834251a8989",
     "MST §1167: add bounded no-redirect metadata-only HTTPS transport",
     "fb3a307c5349468a7af3de7b24b5e87d282e671f"),
    (1168, "c511c8bbf143615b652b1e14b60689cc04454158",
     "MST §1168: compose safe per-provider discovery receipt and manual Cloud probe",
     "1722d3fd083d36dd11bc6c0fc8e98dd3a73cf90f"),
)


def g61_record_matches(record):
    canonical = json.dumps(record, sort_keys=True, separators=(",", ":"),
                           ensure_ascii=True, allow_nan=False).encode("ascii")
    return sha256_digest(canonical).hexdigest() == G61_RECORD_SHA256


def validate_g61_receipt_comment(issue_number, batch_id, comment_id, record):
    # Existing non-G61 records are unaffected. A copied/mutated G61 receipt
    # cannot activate the exception, even if the same historical SHA is cited.
    if comment_id == G61_RECEIPT_ID or record.get("pr") == G61_PR:
        require(issue_number == 214 and batch_id == G61_BATCH
                and comment_id == G61_RECEIPT_ID and g61_record_matches(record),
                "CEP002_G61_RECEIPT_IDENTITY")


# Owner-approved G68 historical reconciliation, exact original evidence only.
# The final repair is regression-only, never a functional checkpoint.
G68_RECEIPT_ID = 7506557848
G68_RECORD_SHA256 = "e2433474c14c417cd23dfec44277cb2f5ffb61c5b42769d37ee12dcefb3cf23a"
G68_BATCH = "MST-508-001"
G68_PR = 378
G68_BASE = "76e69ddae524593cf1dc59cd9ce0e423d57766cb"
G68_BASE_TREE = "023948a9d9f4e8ebaf9b6a948a4938e56feba80d"
G68_HEAD = "a7c6a8490dc68b023c9c350116bc7df2805509fd"
G68_COMMITS = (
    (1229, "f7752d8489ff379187cc76f1b052ce59bb994607",
     "MST §1229: Bind sanitized DNSE discovery observation to observed native identity",
     "840681ca3886b319188b2d184f253161197970c0"),
    (1230, "5e013246c71194a0e8ff9da552a0517fcb7f2593",
     "MST §1230: Extend offline provider pin for observed DNSE resource; preserve exact URL boundaries",
     "20bce7175f28a4f6d2dd2da80d2135677437d5c5"),
    (1231, "c0c3616cbeb14fc371581822dc6cc841828e5308",
     "MST §1231: Allow DNSE offline DCR policy under exact same-host capability checks",
     "161eb0432d5455f66c030f7403f352d5e7fdf9d4"),
    (1232, "f83aa26c6ae76f876332d6d1ae82a4fd479bd660",
     "MST §1232: Bind explicit DNSE refresh grant to advertised capability and registration echo",
     "b0f180aefb7d9df7ef1f0dbc26cf9aea0282e521"),
    (1233, "5b6d1214887507643dfb21ac9636920e5888f88c",
     "MST §1233: Match fresh raw DNSE resource and issuer metadata to observed capability set",
     "bf8d426c55fa9e020a41d530d59022d84dbb589f"),
    (1234, "7fcfb5f08f26d78d6f023e0f456bc07458e4a146",
     "MST §1234: Bind DNSE registration to qualified metadata and explicit HTTPS callback",
     "cbb6329314c65fe87b827df72de73b618826f1a4"),
    (1235, "6a6af677d0f46c717fffa11fa8c17ba2301f10a7",
     "MST §1235: Bind DNSE registration response to explicit token scopes and registered refresh choice",
     "1b59587329fc1ded711b75ab114a12a09f8928c7"),
    (1236, "c24b4eb7fbdbb1eafdc3d16e9a198aef0e8ad1d4",
     "MST §1236: Prepare expiring DNSE authorization intent with exact resource and reviewed scope binding",
     "a8391c2c03efa8677c64b8f0db28cc28cb625edd"),
    (1237, "0019e3b2d8db12fcc6aeb411f01b832880429a1d",
     "MST §1237: Enforce one-use DNSE callback-to-code-exchange and token response binding",
     "937a67f92030d11ea2bae0ed145a8d2b6489550d"),
    (1238, "665e54848ff411af471eb364350782060f5588d3",
     "MST §1238: Bind DNSE refresh rotation to observed capability and exact provider lease",
     "36f4c5519f66325eb3db131bcca749340f9618b0"),
)
G68_REPAIR_SUBJECT = "G68 repair: preserve §1209 no-dispatch regression with offline DNSE pin"
G68_REPAIR_TREE = "5d4a392bcda872cd1995859af57fcd844488c4f6"


def g68_record_matches(record):
    canonical = json.dumps(record, sort_keys=True, separators=(",", ":"),
                           ensure_ascii=True, allow_nan=False).encode("ascii")
    return sha256_digest(canonical).hexdigest() == G68_RECORD_SHA256


def validate_g68_receipt_comment(issue_number, batch_id, comment_id, record):
    if comment_id == G68_RECEIPT_ID or record.get("pr") == G68_PR:
        require(issue_number == 214 and batch_id == G68_BATCH
                and comment_id == G68_RECEIPT_ID and g68_record_matches(record),
                "CEP002_G68_RECEIPT_IDENTITY")


# Owner-approved G77 historical reconciliation: immutable original receipt only.
# No general alternate subject prefix and no extra repair commit.
G77_RECEIPT_ID = 7593775697
G77_RECORD_SHA256 = "f2fd60e5909079d550991687063b38dedc9bea3b9343912dc5d5093c0048b564"
G77_BATCH = "MST-508-001"
G77_PR = 396
G77_BASE = "de5b153e56e4387d215cc00716e5a04204296f4a"
G77_BASE_TREE = "a226e3901921c384265166ac4e2425a9ccc5dedb"
G77_HEAD = "606507cb2b0f414fa6c1cce7ce3f3181ff43ec63"
G77_COMMITS = (
    (1314, "c2ad5041aa46d142368a21370aaaef9707011719",
     "MST §1314: bind negotiated session across exposed page handles",
     "cb89ab802a22b11baf159d49ffcd3512fbbca604"),
    (1315, "4a92ee850ef1ffc2edc9bcb8eb84a034f33fd78a",
     "MST §1315: distinguish primitive types in detached authorization pins",
     "7899b21f0e5688b2cab38cb40b331ed12eab4331"),
    (1316, "cf183144ded11dc85a3653d23c865af17ec5af23",
     "MST §1316: bind standalone dynamic-registration guard to original intent",
     "7ab499819e851de2fbcecba63fbc6cd3b8c66ac0"),
    (1317, "dd78ff48f65f2499fbc69d73df0c552bdcfdec81",
     "MST §1317: bind standalone callback consumer to issued authorization",
     "b9def747ca8bc59c89ed733b9994083401f65c7c"),
    (1318, "57ed95f3f1d921eaaf626eb8753885ab8d7e3684",
     "MST §1318: bind standalone refresh guard to lease and exact intent",
     "ef2fbbcdfe32b611f1e6798dc4ee118245ce0c94"),
    (1319, "8fba5baad713c958a175ffe6b991bd5212d12657",
     "MST §1319: reject rollback across standalone refresh request and response",
     "23fde4f83edebfb18ecfd95dac437dc742f60ed7"),
    (1320, "6d6a4c029d9ea01cf38a41584aabcf0c9502e66e",
     "MST §1320: pin standalone inventory guard against coherent page and session drift",
     "1c557f920f43b0c487e0a7065297ccc6d625f39b"),
    (1321, "481f34b1af89b6443dd8ddf444262bf7de4eae37",
     "MST §1321: reject rollback across standalone inventory page chronology",
     "a032ddbc24f2e24600fff6cbafb4d0127d2cc552"),
    (1322, "eded2e6e99e4626decbadf3b5e4db1e1a98467bc",
     "MST §1322: revalidate caller response envelope at consumption",
     "f862e703b3d3483d4238b125d1a2602a5b22b22f"),
    (1323, "606507cb2b0f414fa6c1cce7ce3f3181ff43ec63",
     "MST §1323: reject equal-valued mutable read wire and retain exact typed request",
     "d4715d55d12bfa6bdf13302691f580d118df1925"),
)


def g77_record_matches(record):
    canonical = json.dumps(record, sort_keys=True, separators=(",", ":"),
                           ensure_ascii=True, allow_nan=False).encode("ascii")
    return sha256_digest(canonical).hexdigest() == G77_RECORD_SHA256


def validate_g77_receipt_comment(issue_number, batch_id, comment_id, record):
    if comment_id == G77_RECEIPT_ID or record.get("pr") == G77_PR:
        require(issue_number == 214 and batch_id == G77_BATCH
                and comment_id == G77_RECEIPT_ID and g77_record_matches(record),
                "CEP002_G77_RECEIPT_IDENTITY")


def verify_group_chain(get, items, base, head, *, batch_id=None, record=None):
    historical = record is not None and record.get("pr") == G61_PR
    if historical:
        require(batch_id == G61_BATCH and base == G61_BASE and head == G61_HEAD
                and items == record["checkpoints"] and g61_record_matches(record),
                "CEP002_G61_RECEIPT_IDENTITY")
    historical_g68 = record is not None and record.get("pr") == G68_PR
    if historical_g68:
        require(batch_id == G68_BATCH and base == G68_BASE and head == G68_HEAD
                and items == record["checkpoints"] and g68_record_matches(record),
                "CEP002_G68_RECEIPT_IDENTITY")
    historical_g77 = record is not None and record.get("pr") == G77_PR
    if historical_g77:
        require(batch_id == G77_BATCH and base == G77_BASE and head == G77_HEAD
                and items == record["checkpoints"] and g77_record_matches(record),
                "CEP002_G77_RECEIPT_IDENTITY")
    previous = base
    parent_tree = get("/commits/" + base)["commit"]["tree"]["sha"]
    if historical_g68:
        require(parent_tree == G68_BASE_TREE, "CEP002_G68_BASE_TREE")
    if historical_g77:
        require(parent_tree == G77_BASE_TREE, "CEP002_G77_BASE_TREE")
    for index, item in enumerate(items):
        commit = get("/commits/" + item["commit"])
        tree = commit["commit"]["tree"]["sha"]
        subject = commit["commit"]["message"].splitlines()[0]
        if historical:
            expected = G61_COMMITS[index]
            subject_ok = (item["checkpoint"], item["commit"], subject, tree) == expected
        elif historical_g68:
            subject_ok = (item["checkpoint"], item["commit"], subject, tree) == G68_COMMITS[index]
        elif historical_g77:
            subject_ok = (item["checkpoint"], item["commit"], subject, tree) == G77_COMMITS[index]
        else:
            subject_ok = subject.startswith(f"§{item['checkpoint']} ")
        require(commit.get("sha") == item["commit"]
                and [p["sha"] for p in commit["parents"]] == [previous]
                and subject_ok
                and sha(tree) and tree != parent_tree, "CEP002_GROUP_COMMIT_CHAIN")
        previous, parent_tree = item["commit"], tree
    if historical_g68:
        repair = get("/commits/" + G68_HEAD)
        tree = repair["commit"]["tree"]["sha"]
        require(repair.get("sha") == G68_HEAD
                and [p["sha"] for p in repair["parents"]] == [previous]
                and repair["commit"]["message"].splitlines()[0] == G68_REPAIR_SUBJECT
                and tree == G68_REPAIR_TREE and tree != parent_tree,
                "CEP002_G68_REPAIR_CHAIN")
        previous = G68_HEAD
    require(previous == head, "CEP002_GROUP_HEAD")

# Owner-approved parked historical drafts only; a reopened ready PR is active.
PARKED_DRAFTS = frozenset((8, 17, 18, 19, 20, 22, 23, 24, 25))


def native_pending_prs(get):
    """Inventory only, never an acceptance or closure gate."""
    active, parked, seen = [], [], set()
    for page in range(1, 101):
        rows = get(f"/pulls?state=open&per_page=100&page={page}")
        require(isinstance(rows, list) and len(rows) <= 100, "CEP002_OPEN_PR_PAGE")
        for pr in rows:
            require(isinstance(pr, dict), "CEP002_OPEN_PR_IDENTITY")
            number = pr.get("number")
            head, base = pr.get("head"), pr.get("base")
            require(positive(number) and number not in seen
                    and type(pr.get("draft")) is bool
                    and isinstance(head, dict) and isinstance(base, dict)
                    and sha(head.get("sha")) and sha(base.get("sha")),
                    "CEP002_OPEN_PR_IDENTITY")
            seen.add(number)
            row = {"pr": number, "head": head["sha"],
                   "base": base["sha"], "draft": pr["draft"]}
            (parked if number in PARKED_DRAFTS and pr["draft"] else active).append(row)
        if len(rows) < 100:
            return sorted(active, key=lambda p: p["pr"]), sorted(parked, key=lambda p: p["pr"])
    raise ValueError("CEP002_OPEN_PR_INVENTORY_INCOMPLETE")


def native_review(batch):
    """A verified snapshot is ready for consistency review, not permission to stop."""
    require(batch.get("pre_end") == "REVIEW_REQUIRED"
            and "active_open_prs" in batch and "parked_drafts" in batch
            and type(batch.get("main_matches_ledger")) is bool
            and sha(batch.get("last_verified_ledger_main")),
            "CEP002_NATIVE_REVIEW_SNAPSHOT")
    result = dict(batch)
    result.update(execution_mode="BATCH_NATIVE", turn_gate="MEASUREMENT_ONLY",
                  turn_target=None, may_close_automatically=False,
                  pre_end=batch["pre_end"],
                  directive="RECONCILE_AND_CONTINUE_OR_REPORT_REAL_BLOCKER",
                  pre_end_scope="CONSISTENCY_ONLY_OPERATOR_ATTESTED")
    return result

# Migration boundary: only the four verified historical receipts may predate
# turn registration. Newly created batches have no pre-registration credit.
TURN_LEGACY_RECEIPTS = {"MST-508-001": (
    (508, 210, "dcb56917e083b179d17c9579a985fac35fe01b22"),
    (509, 211, "9cb256ad18ae4b81d96d5a94d5deb9aafefac806"),
    (510, 212, "e0dd5b89354ebe6cd97335c3977bb15ef3fac332"),
    (511, 213, "00a1f360daab71e82b748faa48d4e6d75d02f5b9"),
)}
TURN_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,79}")
START_FIELDS = {"batch_id", "turn_id", "start_completed", "remaining_scope", "scope_ref"}
END_FIELDS = {"batch_id", "turn_id", "completed_in_turn", "batch_completed",
              "turn_target", "reason", "next_checkpoint", "scope_exhausted"}


def legacy_turn_prefix(state, records, complete=False):
    allowed = TURN_LEGACY_RECEIPTS.get(state["batch_id"], ())
    actual = tuple((r["checkpoint"], r["pr"], r["merge"]) for r in records)
    require(len(actual) <= len(allowed) and actual == allowed[:len(actual)]
            and (not complete or actual == allowed), "CEP002_UNREGISTERED_RECEIPT")


def turn_start(payload, state, records, turns):
    if not turns:
        legacy_turn_prefix(state, records, complete=True)
    require(isinstance(payload, dict) and set(payload) == START_FIELDS
            and payload["batch_id"] == state["batch_id"], "CEP002_TURN_START_FIELDS")
    identity = payload["turn_id"]
    require(isinstance(identity, str) and TURN_ID.fullmatch(identity) is not None
            and identity not in turns, "CEP002_TURN_ID")
    require(not turns or list(turns.values())[-1]["end"] is not None,
            "CEP002_PREVIOUS_TURN_NOT_RECONCILED")
    require(type(payload["start_completed"]) is int
            and payload["start_completed"] == len(records), "CEP002_TURN_START_COUNT")
    scope, ref = payload["remaining_scope"], payload["scope_ref"]
    require((scope is None and ref is None)
            or (type(scope) is int and 0 <= scope < TURN_MINIMUM
                and isinstance(ref, str) and bool(ref.strip())), "CEP002_TURN_SCOPE")
    turns[identity] = {"start": payload, "end": None}


def turn_target(start):
    scope = start["remaining_scope"]
    return TURN_MINIMUM if scope is None else scope


def turn_end(payload, state, records, turns):
    require(isinstance(payload, dict) and set(payload) == END_FIELDS
            and payload["batch_id"] == state["batch_id"] and bool(turns),
            "CEP002_TURN_END_FIELDS")
    identity = list(turns)[-1]
    turn = turns[identity]
    require(payload["turn_id"] == identity and turn["end"] is None, "CEP002_TURN_END_ID")
    start = turn["start"]
    expected = {"completed_in_turn": len(records) - start["start_completed"],
                "batch_completed": len(records), "turn_target": turn_target(start),
                "next_checkpoint": state["start"] + len(records)}
    require(all(type(payload[k]) is int and payload[k] == v for k, v in expected.items()),
            "CEP002_TURN_END_COUNTS")
    require(isinstance(payload["reason"], str) and bool(payload["reason"].strip())
            and type(payload["scope_exhausted"]) is bool, "CEP002_TURN_END_REASON")
    turn["end"] = payload


def turn_review(batch, turns, identity):
    """Separate turn evidence; chat boundary is operator attested."""
    result = dict(batch)
    result["batch_pre_end"] = batch["pre_end"]
    if identity is None:
        result.update(turn_gate="UNVERIFIED", pre_end="NOT_MET",
                      directive="REGISTER_CURRENT_TURN_BEFORE_EXECUTION",
                      completed_in_turn=None, turn_target=TURN_MINIMUM)
        return result
    require(bool(turns) and identity == list(turns)[-1], "CEP002_CURRENT_TURN_REQUIRED")
    turn = turns[identity]
    start, end = turn["start"], turn["end"]
    count = batch["completed"] - start["start_completed"]
    require(count >= 0, "CEP002_TURN_NEGATIVE_COUNT")
    target = turn_target(start)
    gate = ("PASS" if count >= TURN_MINIMUM else
            "SHORT_SCOPE_REVIEW_REQUIRED" if start["remaining_scope"] is not None
            and count >= target else "NOT_MET")
    ready = (gate in ("PASS", "SHORT_SCOPE_REVIEW_REQUIRED")
             and batch["pre_end"] == "REVIEW_REQUIRED" and end is None)
    result.update(turn_id=identity, turn_start_completed=start["start_completed"],
                  completed_in_turn=count, turn_target=target, turn_gate=gate,
                  remaining_in_turn=max(0, target-count), turn_closed=end is not None,
                  scope_ref=start["scope_ref"], end_report=end,
                  pre_end="REVIEW_REQUIRED" if ready else "NOT_MET",
                  directive=(("REVIEW_SHORT_SCOPE_AND_PRE_END" if gate == "SHORT_SCOPE_REVIEW_REQUIRED"
                              else "REVIEW_PRE_END") if ready else
                             "HISTORICAL_TURN_ONLY" if end is not None else
                             "CONTINUE_OR_REPORT_REAL_BLOCKER"),
                  turn_boundary="OPERATOR_ATTESTED_NOT_CHAT_PLATFORM_VERIFIED")
    return result


def ledger_snapshot(get, issue_number):
    require(positive(issue_number), "CEP002_ISSUE_ID")
    issue = get("/issues/" + str(issue_number))
    require("pull_request" not in issue, "CEP002_NOT_ISSUE")
    require(issue.get("state") == "open", "CEP002_LEDGER_NOT_OPEN")
    state = fenced_json(issue["body"])
    require(isinstance(state, dict) and state.get("schema") == SCHEMA,
            "CEP002_SCHEMA")
    require(isinstance(state.get("batch_id"), str) and state["batch_id"].strip(),
            "CEP002_BATCH_ID")
    require(positive(state.get("start")) and positive(state.get("target"))
            and state["target"] >= 10 and sha(state.get("anchor")),
            "CEP002_TARGET_OR_ANCHOR")
    require(isinstance(state.get("records"), list), "CEP002_RECORDS")
    require("native_activation" not in state, "CEP002_NATIVE_IN_ISSUE_BODY")
    records = list(state["records"])
    legacy_turn_prefix(state, records)
    turns = {}
    page = 1
    while True:
        comments = get(f"/issues/{issue_number}/comments?per_page=100&page={page}")
        for comment in comments:
            body = comment["body"]
            if body.startswith(NATIVE_START):
                native_activation(fenced_json(body), state, records, turns)
                continue
            if body.startswith(GROUP_RECEIPT):
                require("native_activation" in state, "CEP002_GROUP_BEFORE_ACTIVATION")
                payload = fenced_json(body)
                require(isinstance(payload, dict) and set(payload) == {"batch_id", "record"}
                        and payload["batch_id"] == state["batch_id"]
                        and isinstance(payload["record"], dict)
                        and set(payload["record"]) == GROUP_FIELDS, "CEP002_GROUP_RECEIPT")
                validate_g61_receipt_comment(issue_number, state["batch_id"],
                                             comment.get("id"), payload["record"])
                validate_g68_receipt_comment(issue_number, state["batch_id"],
                                             comment.get("id"), payload["record"])
                validate_g77_receipt_comment(issue_number, state["batch_id"],
                                             comment.get("id"), payload["record"])
                records.append(payload["record"])
                continue
            if body.startswith(TURN_START):
                require("native_activation" not in state, "CEP002_LEGACY_TURN_AFTER_ACTIVATION")
                turn_start(fenced_json(body), state, records, turns)
                continue
            if body.startswith(TURN_END):
                require("native_activation" not in state, "CEP002_LEGACY_TURN_AFTER_ACTIVATION")
                turn_end(fenced_json(body), state, records, turns)
                continue
            if not body.startswith("MST-CEP-002 RECEIPT\n"):
                continue
            require("native_activation" not in state, "CEP002_LEGACY_RECEIPT_AFTER_ACTIVATION")
            require(not turns or list(turns.values())[-1]["end"] is None,
                    "CEP002_RECEIPT_WITHOUT_ACTIVE_TURN")
            payload = fenced_json(body)
            require(isinstance(payload, dict) and payload.get("batch_id") == state["batch_id"]
                    and set(payload) == {"batch_id", "record"}, "CEP002_RECEIPT_BATCH")
            records.append(payload["record"])
            if not turns:
                legacy_turn_prefix(state, records)
        if len(comments) < 100:
            break
        page += 1
    # Detect truncated or concurrently changing comment reads. GitHub issue is
    # append-only by project policy, not an immutable or CAS-backed database.
    again = get("/issues/" + str(issue_number))
    require(again["body"] == issue["body"] and again["state"] == issue["state"]
            and again["comments"] == issue["comments"]
            and again["updated_at"] == issue["updated_at"], "CEP002_LEDGER_CHANGED")
    if not turns and "native_activation" not in state:
        legacy_turn_prefix(state, records, complete=True)
    return state, records, turns


def ledger(get, issue_number):
    state, records, _ = ledger_snapshot(get, issue_number)
    return state, records


def successful_run(get, run_id, event, head):
    run = get("/actions/runs/" + str(run_id))
    require(run.get("id") == run_id and run.get("event") == event
            and run.get("head_sha") == head and run.get("path") == WORKFLOW
            and run.get("status") == "completed" and run.get("conclusion") == "success",
            "CEP002_EXACT_CI_REQUIRED")
    if event == "push":
        require(run.get("head_branch") == "main", "CEP002_MAIN_BRANCH")


# Exact workflow history inventoried from protected main.
LEGACY_WORKFLOW_BLOBS = frozenset((
    "d37f6a534915bca6b7a8620832a70226c433da18",
    "e3716d2f318bea91daacc2e59a0a614e8e8a4bfd",
))
SERIAL_WORKFLOW_BLOBS = frozenset((
    "25100b9505f3963aa8f29a0ad276ac2c13d3d6fe",
    "fc61e8141522a32bfa4dd3f8a32c06d6686b0b18",
    "ac227a09e9462403a350e0bf63a0ae2f567fd796",
    "69609b8c5b4e895adb650f2a2fc3c825e36c528e",
    "d3facbb2d6baa9e39d2f1dd95c8db63cf5292b13",
    "138950bd3c7c06d60de6709976f9d7a00373e105",
))
SHARDED_WORKFLOW_BLOB = "1470e1fb11ab7bb91cb3f7f3a1726af70e63b870"
# Exact staged V2 workflow identity; no wildcard or changed historical schema.
V2_WORKFLOW_BLOB = "de6a1ae4eeeebc36d45aa7ad2c715c0276d08658"
V2_PREFLIGHT_JOB = "Exact V2 compatibility preflight"
SHARDED_JOBS = REQUIRED_JOBS | {PUBLISH_JOB, DIAGNOSTIC_JOB} | {
    f"Regression shard ({version} / {part})"
    for version in ("3.11", "3.12") for part in ("0", "1", "2", "3")
} | {f"Reproducible wheel ({version})" for version in ("3.11", "3.12")}


V2_JOBS = SHARDED_JOBS | {V2_PREFLIGHT_JOB}


def workflow_schema(get, commit):
    require(sha(commit), "CEP002_WORKFLOW_COMMIT")
    blob = get("/contents/" + WORKFLOW + "?ref=" + commit).get("sha")
    if commit in LEGACY_MAIN_SHAS:
        require(blob in LEGACY_WORKFLOW_BLOBS, "CEP002_LEGACY_WORKFLOW_IDENTITY")
        return "LEGACY"
    if blob in SERIAL_WORKFLOW_BLOBS:
        return "SERIAL"
    if blob == V2_WORKFLOW_BLOB:
        return "V2"
    require(blob == SHARDED_WORKFLOW_BLOB, "CEP002_WORKFLOW_IDENTITY")
    return "SHARDED"


def native_job_status(get, commit, run_id, schema, event):
    """Verify exact native jobs/checks including new same-attempt evidence."""
    require(event in ("push", "pull_request") and schema in ("LEGACY", "SERIAL", "SHARDED", "V2"),
            "CEP002_NATIVE_SCHEMA_EVENT")
    required = (REQUIRED_JOBS if schema == "LEGACY" else
                V2_JOBS if schema == "V2" else
                SHARDED_JOBS if schema == "SHARDED" else
                REQUIRED_JOBS | {PUBLISH_JOB, DIAGNOSTIC_JOB})
    payload = get(f"/actions/runs/{run_id}/jobs?filter=latest&per_page=100")
    jobs = payload["jobs"]
    if schema in ("SHARDED", "V2"):
        attempt = get(f"/actions/runs/{run_id}")["run_attempt"]
        require(positive(attempt) and all(type(j.get("run_attempt")) is int
                and j["run_attempt"] == attempt for j in jobs),
                "CEP002_MIXED_RUN_ATTEMPT")
    require(payload["total_count"] == len(jobs) == len(required)
            and {j["name"] for j in jobs} == required, "CEP002_MAIN_JOB_SET")
    ids = set()
    for job in jobs:
        expected = "skipped" if job["name"] == (DIAGNOSTIC_JOB if event == "push" else PUBLISH_JOB) else "success"
        require(positive(job.get("id")) and job["id"] not in ids
                and job.get("run_id") == run_id and job.get("head_sha") == commit
                and job.get("status") == "completed" and job.get("conclusion") == expected,
                "CEP002_MAIN_JOB_EVIDENCE")
        ids.add(job["id"])
    # Other workflows (including scheduled cache writers) may share the SHA.
    # Only exact job IDs from the selected CI run count. Bound pagination and
    # fail closed when the matching native checks cannot be found.
    matched = {}
    for page in range(1, 101):
        doc = get(f"/commits/{commit}/check-runs?filter=all&per_page=100&page={page}")
        checks = doc["check_runs"]
        require(isinstance(checks, list) and len(checks) <= 100,
                "CEP002_NATIVE_CHECK_PAGE")
        for check in checks:
            if check.get("id") in ids:
                require(check["id"] not in matched, "CEP002_DUPLICATE_NATIVE_CHECK")
                matched[check["id"]] = check
        if len(matched) == len(ids) or len(checks) < 100:
            break
    for job in jobs:
        check = matched.get(job["id"], {})
        target = f"https://github.com/{REPO}/actions/runs/{run_id}/job/{job['id']}"
        require(check.get("name") == job["name"] and check.get("head_sha") == commit
                and check.get("status") == "completed"
                and check.get("conclusion") == job["conclusion"]
                and check.get("app", {}).get("slug") == "github-actions"
                and check.get("details_url") == target, "CEP002_NATIVE_MAIN_STATUS")
    if schema != "LEGACY" and event == "push":
        statuses = get("/commits/" + commit + "/status")["statuses"]
        matches = [s for s in statuses if s.get("context") == STATUS_CONTEXT]
        target = f"https://github.com/{REPO}/actions/runs/{run_id}"
        require(len(matches) == 1 and matches[0].get("state") == "success"
                and matches[0].get("target_url") == target,
                "CEP002_EXACT_MAIN_PUBLISHER_STATUS")



def main_status(get, commit, run_id):
    schema = workflow_schema(get, commit)
    native_job_status(get, commit, run_id, schema, "push")
    return schema


def verify(get, state, records):
    seen_pr, seen_runs, seen_merge = set(), set(), set()
    previous = state["anchor"]
    count = 0
    activation = state.get("native_activation")
    activated = False
    last_main_run = None
    short_groups = 0
    def activate(previous_sha):
        merge = activation["governance_merge"]
        run = activation["governance_main_run"]
        require(run not in seen_runs and merge not in seen_merge,
                "CEP002_NATIVE_DUPLICATE_GOVERNANCE")
        comparison = get("/compare/" + previous_sha + "..." + merge)
        require(comparison.get("status") == "ahead"
                and comparison["merge_base_commit"]["sha"] == previous_sha,
                "CEP002_NATIVE_GOVERNANCE_ANCESTRY")
        successful_run(get, run, "push", merge)
        main_status(get, merge, run)
        seen_runs.add(run)
        seen_merge.add(merge)
        return merge, run

    for record in records:
        if activation is not None and not activated and count == activation["start_completed"]:
            previous, last_main_run = activate(previous)
            activated = True
        require(isinstance(record, dict), "CEP002_RECORD_FIELDS")
        number = state["start"] + count
        grouped = set(record) == GROUP_FIELDS
        require(grouped == activated, "CEP002_WRONG_RECEIPT_MODE")
        if grouped:
            items = group_items(record, number)
            if len(items) < TURN_MINIMUM:
                short_groups += 1
        else:
            require(set(record) == RECORD_FIELDS, "CEP002_RECORD_FIELDS")
            require(type(record["checkpoint"]) is int and record["checkpoint"] == number,
                    "CEP002_NON_SEQUENTIAL_CHECKPOINT")
            items = None
        pr_id, pr_run, main_run = (record[k] for k in ("pr", "pr_run", "main_run"))
        merge = record["merge"]
        require(all(positive(x) for x in (pr_id, pr_run, main_run))
                and pr_id not in seen_pr and pr_run != main_run
                and not ({pr_run, main_run} & seen_runs)
                and sha(merge) and merge not in seen_merge, "CEP002_DUPLICATE_OR_BAD_ID")
        require(isinstance(record["handoff_receipt"], str)
                and bool(record["handoff_receipt"].strip()), "CEP002_HANDOFF_ATTESTATION")
        pr = get("/pulls/" + str(pr_id))
        require(pr.get("number") == pr_id and pr.get("merged") is True
                and pr.get("merge_commit_sha") == merge
                and pr["base"]["ref"] == "main", "CEP002_MERGED_PR_REQUIRED")
        head, base = pr["head"]["sha"], pr["base"]["sha"]
        require(sha(head) and sha(base), "CEP002_PR_SHA")
        if grouped:
            verify_group_chain(get, items, base, head, batch_id=state['batch_id'], record=record)
        successful_run(get, pr_run, "pull_request", head)
        successful_run(get, main_run, "push", merge)
        commit = get("/commits/" + merge)
        source = get("/commits/" + head)
        require(commit.get("sha") == merge and source.get("sha") == head
                and [p["sha"] for p in commit["parents"]] == [base]
                and commit["commit"]["tree"]["sha"] == source["commit"]["tree"]["sha"],
                "CEP002_SQUASH_PARENT_TREE")
        if base != previous:
            # A separately authorized governance PR may intervene. This proves
            # ancestry only, not authorization or absence of other changes.
            comparison = get("/compare/" + previous + "..." + base)
            require(comparison.get("status") == "ahead"
                    and comparison["merge_base_commit"]["sha"] == previous,
                    "CEP002_CHAIN_ANCESTRY")
        schema = main_status(get, merge, main_run)
        if schema in ("SHARDED", "V2"):
            require(workflow_schema(get, head) == schema, "CEP002_PR_WORKFLOW_IDENTITY")
            native_job_status(get, head, pr_run, schema, "pull_request")
        previous = merge
        seen_pr.add(pr_id)
        seen_runs.update((pr_run, main_run))
        seen_merge.add(merge)
        last_main_run = main_run
        count += len(items) if grouped else 1
    if activation is not None and not activated:
        require(count == activation["start_completed"], "CEP002_NATIVE_START_COUNT")
        previous, last_main_run = activate(previous)
    head = get("/branches/main")["commit"]["sha"]
    require(sha(head), "CEP002_MAIN_SHA")
    if head != previous:
        comparison = get("/compare/" + previous + "..." + head)
        require(comparison.get("status") == "ahead"
                and comparison["merge_base_commit"]["sha"] == previous,
                "CEP002_MAIN_ANCESTRY")
    numeric = count >= state["target"]
    # Native mode retains all exact accepted-receipt checks above. PRE-END
    # only exposes the state to reconcile; it cannot accept or close a group.
    if activation is not None:
        active, parked = native_pending_prs(get)
        pending = {"active_open_prs": active, "parked_drafts": parked,
                   "last_verified_ledger_main": previous,
                   "main_matches_ledger": head == previous}
        ready = True
    else:
        # Historical pre-native turn behavior remains unchanged.
        open_prs = get("/pulls?state=open&per_page=1")
        ready = numeric and not open_prs and head == previous
        if ready:
            main_status(get, head, last_main_run)
        pending = {}
    return {**pending, "batch_id": state["batch_id"], "completed": count,
            "target": state["target"], "remaining": max(0, state["target"] - count),
            "next_checkpoint": state["start"] + count, "main_sha": head,
            "bcg": "PASS" if numeric else "NOT_MET",
            "pre_end": "REVIEW_REQUIRED" if ready else "NOT_MET",
            "directive": "REVIEW_PRE_END" if ready else "CONTINUE_OR_REPORT_REAL_BLOCKER",
            "handoff": "OPERATOR_ATTESTED_NOT_INDEPENDENT_DRIVE_VERIFICATION",
            "group_count": sum(set(r) == GROUP_FIELDS for r in records),
            "short_groups_review_required": short_groups,
            "may_close_automatically": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--issue", required=True, type=int)
    parser.add_argument("--turn-id", help="Latest registered foreground functional turn")
    parser.add_argument("--hosted-full", action="store_true", help="Read-only full live audit; no acceptance authority")
    args = parser.parse_args()
    try:
        if args.hosted_full:
            require(args.turn_id is None, "HOSTED_TURN_ID_UNSUPPORTED")
            from scripts.mst_cep002_hosted import full_audit
            result = full_audit(api, args.issue, ledger_snapshot, verify, native_review)
        else:
            state, records, turns = ledger_snapshot(api, args.issue)
            evidence = verify(api, state, records)
            result = (native_review(evidence) if "native_activation" in state
                      else turn_review(evidence, turns, args.turn_id))
    except (ValueError, KeyError, TypeError, OSError, HTTPException) as exc:
        print(json.dumps({"bcg": "UNVERIFIED", "turn_gate": "UNVERIFIED", "pre_end": "NOT_MET", "error": str(exc)}))
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0 if result["pre_end"] == "REVIEW_REQUIRED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
