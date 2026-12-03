"""§809–818 synthetic temporal isolation contracts; no historical or trade authority."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum
from .replay import require_utc


class Fold809(str, Enum):
    DEVELOPMENT = "DEVELOPMENT"
    VALIDATION = "VALIDATION"
    HOLDOUT = "HOLDOUT"


@dataclass(frozen=True)
class Window809:
    fold: Fold809
    start: datetime
    stop: datetime

    def __post_init__(self) -> None:
        require_utc(self.start)
        require_utc(self.stop)
        if type(self.fold) is not Fold809 or self.start >= self.stop:
            raise ValueError("MST_809_EXACT_HALF_OPEN_WINDOW")

    def contains(self, at: datetime) -> bool:
        require_utc(at)
        return self.start <= at < self.stop

@dataclass(frozen=True)
class TemporalPlan810:
    development: Window809
    validation: Window809
    holdout: Window809
    embargo_seconds: int
    frozen_at: datetime

    def __post_init__(self) -> None:
        require_utc(self.frozen_at)
        if type(self.embargo_seconds) is not int or not 0 <= self.embargo_seconds <= 31622400:
            raise ValueError("MST_810_EXPLICIT_EMBARGO_SECONDS")
        for window,fold in zip(self.windows,tuple(Fold809)):
            if type(window) is not Window809 or window.fold is not fold:
                raise ValueError("MST_810_EXACT_FOLD_ORDER")
            window.__post_init__()
        gap = timedelta(seconds=self.embargo_seconds)
        for a,b in zip(self.windows,self.windows[1:]):
            if b.start-a.stop < gap:
                raise ValueError("MST_810_CHRONOLOGY_AND_EMBARGO")
        if self.frozen_at > self.holdout.start:
            raise ValueError("MST_810_FREEZE_BEFORE_HOLDOUT")

    @property
    def windows(self) -> tuple[Window809,Window809,Window809]:
        return self.development,self.validation,self.holdout

@dataclass(frozen=True)
class Footprint811:
    sample_id: str
    decision_at: datetime
    feature_known_at: datetime
    label_end: datetime
    label_known_at: datetime
    holding_end: datetime

    def __post_init__(self) -> None:
        for at in (self.decision_at,self.feature_known_at,self.label_end,self.label_known_at,self.holding_end):
            require_utc(at)
        if type(self.sample_id) is not str or not self.sample_id.strip():
            raise ValueError("MST_811_EXACT_SAMPLE_ID")
        if self.feature_known_at > self.decision_at:
            raise ValueError("MST_811_FEATURE_LOOKAHEAD")
        if not self.decision_at < self.label_end <= self.label_known_at:
            raise ValueError("MST_811_CAUSAL_LABEL_HORIZON")
        if self.holding_end < self.decision_at:
            raise ValueError("MST_811_CAUSAL_HOLDING_HORIZON")

    @property
    def exposure_end(self) -> datetime:
        return max(self.label_end,self.label_known_at,self.holding_end)

class Disposition812(str, Enum):
    ELIGIBLE = "ELIGIBLE"
    PURGED = "PURGED"
    EMBARGO = "EMBARGO"
    OUTSIDE = "OUTSIDE"
    NOT_KNOWN = "NOT_KNOWN"
    HOLDOUT_SEALED = "HOLDOUT_SEALED"


@dataclass(frozen=True)
class Assignment812:
    sample_id: str
    fold: Fold809 | None
    disposition: Disposition812


def _inside812(sample: Footprint811, window: Window809, as_of: datetime) -> Disposition812:
    if window.fold is Fold809.HOLDOUT:
        return Disposition812.HOLDOUT_SEALED
    if sample.exposure_end >= window.stop:
        return Disposition812.PURGED
    if sample.exposure_end > as_of:
        return Disposition812.NOT_KNOWN
    return Disposition812.ELIGIBLE


def assignment812(plan: TemporalPlan810, sample: Footprint811, as_of: datetime) -> Assignment812:
    require_utc(as_of)
    if type(plan) is not TemporalPlan810 or type(sample) is not Footprint811:
        raise ValueError("MST_812_EXACT_PLAN_AND_FOOTPRINT")
    plan.__post_init__()
    sample.__post_init__()
    for window in plan.windows:
        if window.contains(sample.decision_at):
            return Assignment812(sample.sample_id,window.fold,_inside812(sample,window,as_of))
    reason = (Disposition812.EMBARGO if plan.development.start <= sample.decision_at < plan.holdout.stop
              else Disposition812.OUTSIDE)
    return Assignment812(sample.sample_id,None,reason)

def _inventory813(samples: tuple[Footprint811,...]) -> tuple[Footprint811,...]:
    if type(samples) is not tuple or len(samples)>32768:
        raise ValueError("MST_813_BOUNDED_SAMPLE_INVENTORY")
    if any(type(s) is not Footprint811 for s in samples):
        raise ValueError("MST_813_EXACT_FOOTPRINTS")
    for sample in samples:
        sample.__post_init__()
    if len({s.sample_id for s in samples})!=len(samples):
        raise ValueError("MST_813_UNIQUE_SAMPLE_IDS")
    return tuple(sorted(samples,key=lambda s:(s.decision_at,s.sample_id)))


def partition813(plan: TemporalPlan810, samples: tuple[Footprint811,...],
                 as_of: datetime) -> tuple[Assignment812,...]:
    if type(plan) is not TemporalPlan810:
        raise ValueError("MST_813_EXACT_PLAN")
    plan.__post_init__()
    require_utc(as_of)
    return tuple(assignment812(plan,s,as_of) for s in _inventory813(samples))

@dataclass(frozen=True)
class FoldCounts814:
    fold: Fold809
    eligible: int
    purged: int
    not_known: int
    sealed: int


@dataclass(frozen=True)
class PartitionCounts814:
    folds: tuple[FoldCounts814,...]
    embargo: int
    outside: int
    total: int
    pre_holdout_ready: bool


def _counts814(rows: tuple[Assignment812,...], fold: Fold809) -> FoldCounts814:
    relevant = tuple(r.disposition for r in rows if r.fold is fold)
    return FoldCounts814(fold,relevant.count(Disposition812.ELIGIBLE),
                         relevant.count(Disposition812.PURGED),relevant.count(Disposition812.NOT_KNOWN),
                         relevant.count(Disposition812.HOLDOUT_SEALED))


def counts814(plan: TemporalPlan810, samples: tuple[Footprint811,...], as_of: datetime) -> PartitionCounts814:
    rows = partition813(plan,samples,as_of)
    folds = tuple(_counts814(rows,f) for f in Fold809)
    embargo = sum(r.disposition is Disposition812.EMBARGO for r in rows)
    outside = sum(r.disposition is Disposition812.OUTSIDE for r in rows)
    ready = all(r.eligible>0 and not r.not_known for r in folds[:2])
    return PartitionCounts814(folds,embargo,outside,len(rows),ready)

@dataclass(frozen=True)
class WalkPair815:
    train: Window809
    score: Window809

    def __post_init__(self) -> None:
        if type(self.train) is not Window809 or type(self.score) is not Window809:
            raise ValueError("MST_815_EXACT_WALK_WINDOWS")
        if self.train.fold is not Fold809.DEVELOPMENT or self.score.fold is not Fold809.VALIDATION:
            raise ValueError("MST_815_EXACT_WALK_ROLES")
        self.train.__post_init__()
        self.score.__post_init__()
        if self.train.stop > self.score.start:
            raise ValueError("MST_815_WALK_CHRONOLOGY")


def _pair815(plan: TemporalPlan810, pair: WalkPair815) -> None:
    if type(pair) is not WalkPair815:
        raise ValueError("MST_815_EXACT_WALK_PAIR")
    pair.__post_init__()
    if pair.train.start < plan.development.start or pair.score.stop > plan.validation.stop:
        raise ValueError("MST_815_WALK_PREHOLDOUT_SCOPE")
    if pair.score.start-pair.train.stop < timedelta(seconds=plan.embargo_seconds):
        raise ValueError("MST_815_WALK_EMBARGO")


@dataclass(frozen=True)
class WalkPlan815:
    plan: TemporalPlan810
    pairs: tuple[WalkPair815,...]

    def __post_init__(self) -> None:
        if type(self.plan) is not TemporalPlan810:
            raise ValueError("MST_815_EXACT_TEMPORAL_PLAN")
        self.plan.__post_init__()
        if type(self.pairs) is not tuple or not 1<=len(self.pairs)<=256:
            raise ValueError("MST_815_BOUNDED_WALK_PAIRS")
        for pair in self.pairs:
            _pair815(self.plan,pair)
        for a,b in zip(self.pairs,self.pairs[1:]):
            if a.score.stop > b.score.start or a.train.start > b.train.start or a.train.stop > b.train.stop:
                raise ValueError("MST_815_ORDERED_NONOVERLAP_WALK_SCORES")

@dataclass(frozen=True)
class WalkSamples816:
    train_ids: tuple[str,...]
    score_ids: tuple[str,...]
    purged_ids: tuple[str,...]


def _walk_samples816(pair: WalkPair815, samples: tuple[Footprint811,...]) -> WalkSamples816:
    train = tuple(s for s in samples if pair.train.contains(s.decision_at))
    score = tuple(s for s in samples if pair.score.contains(s.decision_at))
    train_ids = tuple(s.sample_id for s in train if s.exposure_end < pair.train.stop)
    score_ids = tuple(s.sample_id for s in score if s.exposure_end < pair.score.stop)
    purged = tuple(s.sample_id for s in train if s.exposure_end >= pair.train.stop)
    purged += tuple(s.sample_id for s in score if s.exposure_end >= pair.score.stop)
    return WalkSamples816(train_ids,score_ids,purged)


def walk_samples816(walk: WalkPlan815, samples: tuple[Footprint811,...],
                    as_of: datetime) -> tuple[WalkSamples816,...]:
    require_utc(as_of)
    if type(walk) is not WalkPlan815:
        raise ValueError("MST_816_EXACT_WALK_PLAN")
    walk.__post_init__()
    if as_of < walk.pairs[-1].score.stop:
        raise ValueError("MST_816_WALK_NOT_COMPLETELY_OBSERVED")
    inventory = _inventory813(samples)
    return tuple(_walk_samples816(pair,inventory) for pair in walk.pairs)

@dataclass(frozen=True)
class Selection817:
    plan: TemporalPlan810
    samples: tuple[Footprint811,...]
    candidate_ids: tuple[str,...]
    selected_id: str
    scoring_ids: tuple[str,...]
    frozen_at: datetime

    def __post_init__(self) -> None:
        require_utc(self.frozen_at)
        if type(self.plan) is not TemporalPlan810:
            raise ValueError("MST_817_EXACT_TEMPORAL_PLAN")
        self.plan.__post_init__()
        if not self.plan.validation.stop <= self.frozen_at <= self.plan.holdout.start:
            raise ValueError("MST_817_SELECTION_BEFORE_HOLDOUT")
        _family817(self)
        _scoring817(self)


def _family817(selection: Selection817) -> None:
    ids = selection.candidate_ids
    if type(ids) is not tuple or not 1<=len(ids)<=4096:
        raise ValueError("MST_817_BOUNDED_CANDIDATES")
    if any(type(x) is not str or not x.strip() for x in ids):
        raise ValueError("MST_817_EXACT_CANDIDATE_IDS")
    if len(set(ids))!=len(ids) or selection.selected_id not in ids:
        raise ValueError("MST_817_FROZEN_CANDIDATE_FAMILY")


def _scoring817(selection: Selection817) -> None:
    if any(s.decision_at >= selection.plan.holdout.start for s in _inventory813(selection.samples)):
        raise ValueError("MST_817_NO_HOLDOUT_FOOTPRINT_IN_SELECTION")
    rows = partition813(selection.plan,selection.samples,selection.frozen_at)
    expected = tuple(r.sample_id for r in rows if r.fold is Fold809.VALIDATION
                     and r.disposition is Disposition812.ELIGIBLE)
    if not expected or not counts814(selection.plan,selection.samples,selection.frozen_at).pre_holdout_ready:
        raise ValueError("MST_817_COMPLETE_PREHOLDOUT_EVIDENCE")
    if type(selection.scoring_ids) is not tuple or selection.scoring_ids!=expected:
        raise ValueError("MST_817_EXACT_VALIDATION_SAMPLE_IDS")

from dataclasses import asdict
from hashlib import sha256
import json


@dataclass(frozen=True)
class HoldoutReview818:
    selection_digest: str
    evidence_digest: str
    eligible_ids: tuple[str,...]
    purged_ids: tuple[str,...]
    scope: str = "SYNTHETIC_HOLDOUT_FOOTPRINT_REVIEW_ONLY"
    historical_backtest_run: bool = False
    holdout_unsealed: bool = False
    decision: str = "NO_TRADE"


def _digest818(value: object) -> str:
    payload = json.dumps(value,default=str,sort_keys=True,separators=(",",":"))
    return sha256(payload.encode("utf-8")).hexdigest()


def _holdout818(selection: Selection817, samples: tuple[Footprint811,...]) -> tuple[Footprint811,...]:
    inventory = _inventory813(samples)
    used = {s.sample_id for s in selection.samples}
    for s in inventory:
        if s.sample_id in used or not selection.plan.holdout.contains(s.decision_at):
            raise ValueError("MST_818_DISJOINT_HOLDOUT_INVENTORY")
    return inventory


def holdout_review818(selection: Selection817, samples: tuple[Footprint811,...],
                       as_of: datetime) -> HoldoutReview818:
    require_utc(as_of)
    if type(selection) is not Selection817:
        raise ValueError("MST_818_EXACT_FROZEN_SELECTION")
    selection.__post_init__()
    if as_of < selection.plan.holdout.stop:
        raise ValueError("MST_818_HOLDOUT_WINDOW_NOT_CLOSED")
    inventory = _holdout818(selection,samples)
    eligible = tuple(s.sample_id for s in inventory if s.exposure_end < selection.plan.holdout.stop)
    purged = tuple(s.sample_id for s in inventory if s.exposure_end >= selection.plan.holdout.stop)
    digest = _digest818(asdict(selection))
    evidence = _digest818((digest,tuple(asdict(s) for s in inventory),as_of))
    return HoldoutReview818(digest,evidence,eligible,purged)
