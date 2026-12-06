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
