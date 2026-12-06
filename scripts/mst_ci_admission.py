"""Read-only CI admission recommendations for MST; not a gate or API writer."""
from __future__ import annotations

from dataclasses import dataclass
import re

REPO = "ngluonghoa/MST"
WORKFLOW = ".github/workflows/ci.yml"
WORKFLOW_BLOB = "de6a1ae4eeeebc36d45aa7ad2c715c0276d08658"
_SHA = re.compile(r"[0-9a-f]{40}")
_NUMERIC = re.compile(r"batch-native/mst-[0-9]+-[0-9]+-[0-9]+-[0-9]+")
_ACTIVE = frozenset(("queued", "in_progress", "waiting", "pending", "requested"))


def official_branch(batch_id: str, first: int, last: int) -> str:
    """Use the existing official push-exclusion, not a new trigger rule."""
    if (not isinstance(batch_id,str) or not re.fullmatch(r"MST-[0-9]+-[0-9]+",batch_id)
            or type(first) is not int or type(last) is not int or not 1 <= first <= last):
        raise ValueError("CI_ADMISSION_SCOPE")
    return "batch-native/"+batch_id.lower()+f"-{first}-{last}"


def push_excluded(branch: str) -> bool:
    return isinstance(branch,str) and _NUMERIC.fullmatch(branch) is not None


@dataclass(frozen=True)
class CheckpointCommit:
    number: int
    sha: str
    parent: str
    tree: str
    subject: str
    tests: tuple[str,...]


def validate_batch(base: str, base_tree: str, first: int, last: int,
                   commits: tuple[CheckpointCommit,...], *, short_scope: bool=False) -> str:
    """Pre-publication advisory validation; no acceptance or test execution."""
    if (not isinstance(base,str) or not _SHA.fullmatch(base)
            or not isinstance(base_tree,str) or not _SHA.fullmatch(base_tree)
            or type(first) is not int or type(last) is not int or not 1 <= first <= last
            or type(short_scope) is not bool or not isinstance(commits,tuple)
            or len(commits)!=last-first+1 or (len(commits)<10 and not short_scope)):
        raise ValueError("CI_ADMISSION_INCOMPLETE_BATCH")
    previous, previous_tree = base, base_tree
    seen = {base}
    for number, c in enumerate(commits, first):
        if (not isinstance(c,CheckpointCommit) or type(c.number) is not int or c.number != number
                or not isinstance(c.sha,str) or not _SHA.fullmatch(c.sha) or c.sha in seen
                or c.parent != previous or not isinstance(c.tree,str) or not _SHA.fullmatch(c.tree)
                or c.tree == previous_tree or not isinstance(c.subject,str)
                or not c.subject.startswith(f"§{number} ") or c.subject.splitlines() != [c.subject]
                or not isinstance(c.tests,tuple) or not c.tests
                or any(not isinstance(t,str) or not t.strip() for t in c.tests)):
            raise ValueError("CI_ADMISSION_COMMIT_CHAIN")
        seen.add(c.sha)
        previous, previous_tree = c.sha,c.tree
    return previous


@dataclass(frozen=True)
class Run:
    run_id: int
    attempt: int
    repo: str
    workflow_path: str
    workflow_blob: str
    event: str
    branch: str
    head: str
    status: str


def cancellation_candidate(run: Run, *, current_branch_head: str | None,
                           exact_pr: Run | None = None,
                           protected_ids: frozenset[int] = frozenset(),
                           superseded: bool = False, inventory_complete: bool = False) -> str:
    """Advisory only. Never cancel, grant acceptance, or reuse another event's CI.

    protected_ids includes all receipt, proof, owner-pinned, and exact CI runs.
    inventory_complete means caller verified current branch/PR/ledger inventory.
    superseded means caller proved the old SHA is not needed by any live ref,
    receipt or proof. No cancellation on unknown information.
    """
    if (not inventory_complete or not isinstance(run,Run) or type(run.run_id) is not int
            or run.run_id <= 0 or type(run.attempt) is not int or run.attempt <= 0
            or run.repo != REPO or run.workflow_path != WORKFLOW or run.workflow_blob != WORKFLOW_BLOB
            or run.event != "push" or not isinstance(run.branch,str) or run.branch == "main"
            or not run.branch.startswith("batch-native/") or not isinstance(run.head,str)
            or not _SHA.fullmatch(run.head) or run.status not in _ACTIVE or run.run_id in protected_ids
            or not isinstance(current_branch_head,str) or not _SHA.fullmatch(current_branch_head)):
        return "KEEP"
    if run.head != current_branch_head and superseded is True:
        return "REVIEW_SUPERSEDED_PUSH"
    if (run.head == current_branch_head and isinstance(exact_pr,Run)
            and exact_pr.run_id != run.run_id and exact_pr.run_id in protected_ids
            and exact_pr.repo == REPO and exact_pr.workflow_path == WORKFLOW
            and exact_pr.workflow_blob == WORKFLOW_BLOB and exact_pr.event == "pull_request"
            and exact_pr.branch == run.branch and exact_pr.head == run.head
            and exact_pr.status in _ACTIVE):
        return "REVIEW_DUPLICATE_PUSH"
    return "KEEP"


@dataclass(frozen=True)
class PRIdentity:
    repo: str
    number: int
    workflow_id: int
    workflow_blob: str
    head: str
    base: str
    tested_sha: str

    def valid(self) -> bool:
        return (self.repo == REPO and _positive(self.number)
                and _positive(self.workflow_id) and self.workflow_blob == WORKFLOW_BLOB
                and all(_valid_sha(v) for v in (self.head, self.base, self.tested_sha)))


def _positive(value: object) -> bool:
    return type(value) is int and value > 0


def _valid_sha(value: object) -> bool:
    return isinstance(value,str) and _SHA.fullmatch(value) is not None


@dataclass(frozen=True)
class PRRun:
    repo: str
    number: int
    workflow_id: int
    workflow_blob: str
    run_id: int
    attempt: int
    event: str
    head: str
    base: str
    tested_sha: str
    status: str

    def valid(self) -> bool:
        return (self.repo == REPO and self.workflow_blob == WORKFLOW_BLOB
                and all(_positive(v) for v in (self.number,self.workflow_id,self.run_id,self.attempt))
                and all(_valid_sha(v) for v in (self.head,self.base,self.tested_sha)))


def staging_advice(checkpoints: int, *, eligible_scope_complete: bool,
                   short_scope_reason: str | None = None) -> str:
    """Publication advice only; exact chain validation remains separate."""
    if type(checkpoints) is not int or checkpoints < 0 or type(eligible_scope_complete) is not bool:
        raise ValueError("CI_ADMISSION_SCOPE")
    if short_scope_reason is not None and (not isinstance(short_scope_reason,str)
                                           or not short_scope_reason.strip()):
        raise ValueError("CI_ADMISSION_SHORT_SCOPE")
    if not eligible_scope_complete or checkpoints == 0:
        return "STAGE_WITHOUT_PR"
    return "PUBLISH_GROUP_ONCE" if checkpoints >= 10 or short_scope_reason else "STAGE_WITHOUT_PR"


def queue_advice(current: PRIdentity, runs: tuple[PRRun,...], *,
                 inventory_complete: bool = False,
                 protected_ids: frozenset[int] = frozenset()) -> tuple[dict[str,object],...]:
    """Classify same-PR CI only. No cancellation or acceptance authority.

    Caller attests exact native inventory, tested synthetic merge identity,
    required checks, receipt/proof dependencies and current PR state.
    Unknown and inconsistent identity fails closed. A replacement is not
    evidence of success, and a changed base is not a redundant run.
    """
    if not isinstance(current,PRIdentity) or not current.valid():
        raise ValueError("CI_ADMISSION_PR_IDENTITY")
    if type(inventory_complete) is not bool or not isinstance(protected_ids,frozenset) or any(
            not _positive(i) for i in protected_ids):
        raise ValueError("CI_ADMISSION_INVENTORY")
    if not isinstance(runs,tuple) or any(not isinstance(r,PRRun) for r in runs):
        raise ValueError("CI_ADMISSION_RUNS")
    identities = [(r.repo,r.run_id,r.attempt) for r in runs
                  if isinstance(r.repo,str) and _positive(r.run_id) and _positive(r.attempt)]
    if len(identities) != len(set(identities)):
        raise ValueError("CI_ADMISSION_DUPLICATE_RUN")
    # Different attempts may coexist in evidence, but must agree on immutable
    # identity. Do not infer the currently required attempt by ordering.
    by_id = {}
    for r in runs:
        if r.valid():
            key = (r.repo,r.run_id)
            identity = (r.number,r.workflow_id,r.workflow_blob,r.event,r.head,r.base,r.tested_sha)
            if key in by_id and by_id[key] != identity:
                raise ValueError("CI_ADMISSION_CONFLICTING_RUN")
            by_id[key] = identity

    def same_pr(r):
        return (r.valid() and r.event == "pull_request" and r.number == current.number
                and r.workflow_id == current.workflow_id and r.workflow_blob == current.workflow_blob)

    def exact(r):
        return same_pr(r) and (r.head,r.base,r.tested_sha) == (current.head,current.base,current.tested_sha)

    active = [r for r in runs if exact(r) and isinstance(r.status,str) and r.status in _ACTIVE]
    rows = []
    for r in runs:
        if not same_pr(r) or not isinstance(r.status,str):
            reason = "PROTECT_OTHER_OR_UNVERIFIED"
        elif r.status == "completed":
            reason = "PRESERVE_HISTORICAL_EVIDENCE"
        elif r.run_id in protected_ids:
            reason = "PROTECT_REQUIRED_OR_PINNED"
        elif not inventory_complete or r.status not in _ACTIVE:
            reason = "PROTECT_UNVERIFIED_INVENTORY"
        elif exact(r):
            reason = ("REVIEW_EXACT_DUPLICATES_KEEP_REQUIRED_CHECKS"
                      if len({a.run_id for a in active}) > 1 else "PROTECT_CURRENT_EXACT")
        elif r.base == current.base and r.head != current.head and active:
            reason = "REVIEW_SUPERSEDED_HEAD"
        else:
            reason = "PROTECT_UNVERIFIED_OR_BASE_CHANGED"
        rows.append({"run_id":r.run_id,"attempt":r.attempt,"advice":reason,
                     "cancel_authorized":False})
    return tuple(rows)
