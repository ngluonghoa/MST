"""§859–868 synthetic forward/paper evidence; no live, release or trade authority."""
from dataclasses import asdict, dataclass
from datetime import datetime
from enum import Enum
from fractions import Fraction

from .replay import require_utc
from .synthetic_selection819 import Holdout827, holdout_result828, _digest819


def _key859(value: str) -> bool:
    return type(value) is str and 0 < len(value) <= 256 and value == value.strip()


def _hash859(value: str) -> bool:
    return type(value) is str and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


@dataclass(frozen=True)
class ForwardPlan859:
    holdout: Holdout827
    baseline_id: str
    baseline_declared_at: datetime
    declared_at: datetime
    start: datetime
    stop: datetime

    def __post_init__(self) -> None:
        if type(self.holdout) is not Holdout827:
            raise ValueError("MST_859_EXACT_HOLDOUT")
        self.holdout.__post_init__()
        self._times()
        self._baseline()

    def _times(self) -> None:
        for at in (self.baseline_declared_at, self.declared_at, self.start, self.stop):
            require_utc(at)
        plan = self.holdout.verified.matrix.family.selection.plan
        if not self.baseline_declared_at <= plan.holdout.start:
            raise ValueError("MST_859_BASELINE_PRE_HOLDOUT")
        if not max(plan.holdout.stop, self.holdout.as_of) <= self.declared_at <= self.start < self.stop:
            raise ValueError("MST_859_DISJOINT_FORWARD")

    def _baseline(self) -> None:
        family = self.holdout.verified.matrix.family
        if not _key859(self.baseline_id) or self.baseline_id == self.holdout.verified.selected.candidate_id:
            raise ValueError("MST_859_DISTINCT_BASELINE")
        if self.baseline_id not in {c.candidate_id for c in family.candidates}:
            raise ValueError("MST_859_BASELINE_IN_FROZEN_FAMILY")

    @property
    def baseline_digest(self) -> str:
        return next(c.digest for c in self.holdout.verified.matrix.family.candidates
                    if c.candidate_id == self.baseline_id)

    @property
    def digest(self) -> str:
        return _digest819((holdout_result828(self.holdout).evidence_digest, self.baseline_digest,
                           self.baseline_declared_at, self.declared_at, self.start, self.stop))
