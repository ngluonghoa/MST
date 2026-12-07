"""Read-only speculative CI comparison candidate; no acceptance authority.

Inputs are independently verified, normalized artifact facts, not raw claims
from PR comments. This module never promotes a GitHub check or skips CI.
"""
from dataclasses import dataclass
import re

REPO = "ngluonghoa/MST"
WORKFLOW = ".github/workflows/ci.yml"
VERSIONS = ("3.11", "3.12")
REQUIRED_QA = ("bandit", "coverage", "mutation", "types", "wheel", "contracts")


def _hex(value, size):
    return isinstance(value, str) and re.fullmatch(
        r"[0-9a-f]{" + str(size) + r"}", value
    ) is not None and value != "0" * size


@dataclass(frozen=True)
class Snapshot:
    repo: str
    workflow: str
    workflow_blob: str
    checkout: str
    tree: str
    base: str
    head: str
    event: str
    run: int
    attempt: int
    environment: str
    dependencies: str
    layout: str

    def valid(self):
        return (
            self.repo == REPO and self.workflow == WORKFLOW
            and self.event in ("push", "pull_request")
            and all(_hex(v, 40) for v in (
                self.workflow_blob, self.checkout, self.tree, self.base, self.head
            ))
            and all(_hex(v, 64) for v in (
                self.environment, self.dependencies, self.layout
            ))
            and type(self.run) is int and self.run > 0
            and type(self.attempt) is int and self.attempt > 0
        )


@dataclass(frozen=True)
class PythonProof:
    version: str
    inventory: str
    outcomes: str
    arcs: str
    wheel_members: str
    total: int
    passed: int

    def valid(self):
        return (
            self.version in VERSIONS
            and all(_hex(v, 64) for v in (
                self.inventory, self.outcomes, self.arcs, self.wheel_members
            ))
            and type(self.total) is int and self.total > 0
            and type(self.passed) is int and self.passed == self.total
        )


@dataclass(frozen=True)
class Evidence:
    snapshot: Snapshot
    python: tuple
    qa: tuple
    native_success: bool
    verified_artifacts: bool

    def valid(self):
        return (
            isinstance(self.snapshot, Snapshot) and self.snapshot.valid()
            and self.native_success is True and self.verified_artifacts is True
            and isinstance(self.python, tuple) and len(self.python) == 2
            and all(isinstance(p, PythonProof) and p.valid() for p in self.python)
            and tuple(p.version for p in self.python) == VERSIONS
            and isinstance(self.qa, tuple) and len(self.qa) == len(REQUIRED_QA)
            and all(isinstance(item, tuple) and len(item) == 2
                    and _hex(item[1], 64) for item in self.qa)
            and tuple(item[0] for item in self.qa) == REQUIRED_QA
        )


def compare(source, target):
    """Compare complete evidence; an equivalence result is diagnostic only.

    SHA/base/event differences are recorded, not hidden. Environment digest
    must include event-sensitive test inputs; dependency and layout digests
    must be independently verified. Full exact PR/Main requirements remain.
    """
    result = {"acceptance_authority": False, "skip_exact_ci": False}
    if not (isinstance(source, Evidence) and source.valid()
            and isinstance(target, Evidence) and target.valid()):
        return dict(result, status="UNVERIFIED", reasons=("INVALID_EVIDENCE",))
    a, b = source.snapshot, target.snapshot
    if a.run == b.run and a.attempt == b.attempt and a != b:
        return dict(result, status="UNVERIFIED", reasons=("RUN_IDENTITY_CONFLICT",))
    reasons = tuple(k.upper() for k in (
        "tree", "workflow_blob", "environment", "dependencies", "layout"
    ) if getattr(a, k) != getattr(b, k))
    if source.python != target.python:
        reasons += ("PYTHON_PROOF",)
    if source.qa != target.qa:
        reasons += ("QA_PROOF",)
    if reasons:
        return dict(result, status="FRESH_PROOF_REQUIRED", reasons=reasons)
    if a == b:
        return dict(result, status="SAME_RUN_DIAGNOSTIC", reasons=())
    return dict(result, status="EQUIVALENT_DIAGNOSTIC", reasons=(),
                changed_identity=tuple(k for k in (
                    "checkout", "base", "head", "event", "run", "attempt"
                ) if getattr(a, k) != getattr(b, k)))
