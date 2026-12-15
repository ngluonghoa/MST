"""P5 chronological candidate walk-forward orchestration (E01/E03/D04).
Inputs remain source-pinned review evidence. This is not an authenticated
holdout, calibrated model, licensed historical test, fill or trade authority.
No automatic selection or tuning; existing shared detector performs replay.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
import re
from scripts.mst_product_backtest1662 import PinnedBacktestSource
from scripts.mst_product_pipeline1664 import replay_pinned_candidates
from swing_trading.unified_mode459 import CandidateProfile459, _typed
from swing_trading.validation_replay461 import ValidationPlan461
from swing_trading.cross_zone_validation630 import CrossZoneSequence630
from swing_trading.detector_phase_validation649 import phase_geometry657


class WalkForwardDenied(ValueError):
    """Fixed, non-sensitive diagnostics."""


def _times(values, limit):
    if (type(values) is not tuple or not 1 <= len(values) <= limit
            or any(type(t) is not datetime or t.tzinfo is not timezone.utc for t in values)
            or any(a >= b for a,b in zip(values,values[1:]))):
        raise WalkForwardDenied("ordered explicit UTC cutoffs required")
    return values


def _seconds(value):
    if type(value) is not int or not 0 <= value <= 31622400:
        raise WalkForwardDenied("bounded explicit time gap required")
    return value


@dataclass(frozen=True)
class FoldWindow:
    number: int
    train: tuple[datetime, ...]
    score: tuple[datetime, ...]
    horizon_seconds: int
    embargo_seconds: int

    def __post_init__(self):
        if type(self.number) is not int or not 1 <= self.number <= 33:
            raise WalkForwardDenied("bounded fold number required")
        _times(self.train, 256)
        _times(self.score, 32)
        gap = _seconds(self.horizon_seconds) + _seconds(self.embargo_seconds)
        if self.train[-1] >= self.score[0] or self.train[-1] + timedelta(seconds=gap) > self.score[0]:
            raise WalkForwardDenied("training label horizon overlaps scoring embargo")

def build_windows(cutoffs, *, train_count, score_count, horizon_seconds, embargo_seconds, expanding):
    """No calendar inference: caller supplies chronological cutoff inventory."""
    _times(cutoffs, 512)
    if (type(train_count) is not int or not 1 <= train_count <= 256
            or type(score_count) is not int or not 1 <= score_count <= 32
            or type(expanding) is not bool):
        raise WalkForwardDenied("explicit bounded window sizes required")
    gap = timedelta(seconds=_seconds(horizon_seconds)+_seconds(embargo_seconds))
    out=[]
    pos=train_count
    while pos+score_count <= len(cutoffs):
        eligible=tuple(t for t in cutoffs[:pos] if t < cutoffs[pos] and t+gap <= cutoffs[pos])
        if len(eligible)>=train_count:
            train=eligible if expanding else eligible[-train_count:]
            if len(out)>=32:
                raise WalkForwardDenied("too many development windows")
            out.append(FoldWindow(len(out)+1,train,cutoffs[pos:pos+score_count],
                                  horizon_seconds,embargo_seconds))
            pos+=score_count
        else:
            pos+=1
    if not out:
        raise WalkForwardDenied("no complete purged development window")
    return tuple(out)

@dataclass(frozen=True)
class WalkForwardStudy:
    development: tuple[FoldWindow, ...]
    holdout: FoldWindow
    inventory_revision: str
    universe_revision: str

    def __post_init__(self):
        if (type(self.development) is not tuple or not 1<=len(self.development)<=32
                or any(type(f) is not FoldWindow for f in self.development)
                or type(self.holdout) is not FoldWindow
                or tuple(f.number for f in self.development)!=tuple(range(1,len(self.development)+1))
                or self.holdout.number!=len(self.development)+1
                or any(type(v) is not str or not re.fullmatch(r"[A-Za-z0-9._:-]{1,128}",v)
                       for v in (self.inventory_revision,self.universe_revision))):
            raise WalkForwardDenied("explicit study inventory and holdout required")
        scores=tuple(t for f in self.development for t in f.score)
        _times(scores,1024)
        if (max(scores[-1],max(f.train[-1] for f in self.development))>=self.holdout.score[0]
                or scores[-1]+timedelta(seconds=self.holdout.horizon_seconds+self.holdout.embargo_seconds)>self.holdout.score[0]
                or any(f.horizon_seconds!=self.holdout.horizon_seconds or f.embargo_seconds!=self.holdout.embargo_seconds
                       for f in self.development)):
            raise WalkForwardDenied("holdout intersects development or purge boundary")


def reserve_study(cutoffs, *, holdout_count, train_count, score_count, horizon_seconds,
                  embargo_seconds, expanding, inventory_revision, universe_revision):
    _times(cutoffs,512)
    if type(holdout_count) is not int or not 1<=holdout_count<=32 or holdout_count>=len(cutoffs):
        raise WalkForwardDenied("explicit final holdout required")
    score=cutoffs[-holdout_count:]
    gap=timedelta(seconds=_seconds(horizon_seconds)+_seconds(embargo_seconds))
    development=tuple(t for t in cutoffs[:-holdout_count] if t+gap<=score[0] and t<score[0])
    folds=build_windows(development,train_count=train_count,score_count=score_count,
                        horizon_seconds=horizon_seconds,embargo_seconds=embargo_seconds,expanding=expanding)
    train=development if expanding else development[-train_count:]
    holdout=FoldWindow(len(folds)+1,train,score,horizon_seconds,embargo_seconds)
    return WalkForwardStudy(folds,holdout,inventory_revision,universe_revision)

def _digest(value):
    return sha256(json.dumps(value,ensure_ascii=True,separators=(",",":"),allow_nan=False).encode("ascii")).hexdigest()


@dataclass(frozen=True)
class TrainingEvidence:
    window: FoldWindow
    source_scope: tuple[str, str, str, str]
    frame_digests: tuple[str, ...]
    ready_frames: int
    blocked_frames: int

    @property
    def digest(self):
        return _digest([self.window.number,[t.isoformat() for t in self.window.train],
                        list(self.source_scope),self.frame_digests,self.ready_frames,self.blocked_frames,
                        self.window.horizon_seconds,self.window.embargo_seconds])


def training_evidence(source, window):
    """Only exact visible training frames; no scoring or holdout rows disclosed."""
    if type(source) is not PinnedBacktestSource or type(window) is not FoldWindow:
        raise WalkForwardDenied("explicit source and training window required")
    digests=[]
    ready=0
    for t in window.train:
        f=source.frame(t)
        digests.append(_digest([t.isoformat(),[_typed(e.payload) for e in f.events],
                                [[_typed(k),why] for k,why in f.blocked]]))
        ready+=int(bool(f.events) and not f.blocked)
    return TrainingEvidence(window,(source.provider,source.instrument_id,source.exchange,source.price_basis.value),
                            tuple(digests),ready,len(window.train)-ready)

@dataclass(frozen=True)
class FrozenTrial:
    number: int
    trial_id: str
    profile: CandidateProfile459
    training_digest: str
    frozen_at: datetime

    def __post_init__(self):
        if (type(self.number) is not int or not 1<=self.number<=33
                or type(self.trial_id) is not str or not re.fullmatch(r"[A-Za-z0-9._:-]{1,128}",self.trial_id)
                or type(self.profile) is not CandidateProfile459 or self.profile.trend_plan is not None
                or type(self.training_digest) is not str or not re.fullmatch("[a-f0-9]{64}",self.training_digest)
                or type(self.frozen_at) is not datetime or self.frozen_at.tzinfo is not timezone.utc):
            raise WalkForwardDenied("explicit candidate trial freeze required")


def freeze_trial(evidence, *, trial_id, profile, frozen_at):
    if type(evidence) is not TrainingEvidence:
        raise WalkForwardDenied("exact training evidence required")
    window=evidence.window
    if (type(frozen_at) is not datetime or frozen_at.tzinfo is not timezone.utc
            or not window.train[-1]+timedelta(seconds=window.horizon_seconds)<=frozen_at<window.score[0]):
        raise WalkForwardDenied("trial freeze outside purged window")
    return FrozenTrial(window.number,trial_id,profile,evidence.digest,frozen_at)

@dataclass(frozen=True)
class FoldResult:
    window: FoldWindow
    trial: FrozenTrial
    training: TrainingEvidence
    sequence: CrossZoneSequence630 = field(repr=False)

    def __post_init__(self):
        if (type(self.window) is not FoldWindow or type(self.trial) is not FrozenTrial
                or type(self.training) is not TrainingEvidence or self.training.window!=self.window
                or self.trial.number!=self.window.number or self.trial.training_digest!=self.training.digest
                or type(self.sequence) is not CrossZoneSequence630
                or self.sequence.private_plan.profile!=self.trial.profile
                or self.sequence.private_plan.frozen_at_utc!=self.trial.frozen_at
                or self.sequence.private_plan.scoring_cutoffs_utc!=self.window.score
                or tuple(f.cutoff_utc for f in self.sequence.private_frames)!=self.window.score
                or self.sequence.action_eligible):
            raise WalkForwardDenied("fold execution identity mismatch")


def run_fold(source, window, trial, *, m5_armed):
    if type(trial) is not FrozenTrial or type(m5_armed) is not bool:
        raise WalkForwardDenied("exact frozen trial and M5 state required")
    training=training_evidence(source,window)
    checked=freeze_trial(training,trial_id=trial.trial_id,profile=trial.profile,frozen_at=trial.frozen_at)
    if checked!=trial:
        raise WalkForwardDenied("training source revision differs from frozen trial")
    plan=ValidationPlan461(trial.profile,window.train[-1]+timedelta(seconds=window.horizon_seconds),
                           trial.frozen_at,window.embargo_seconds,window.score)
    sequence=replay_pinned_candidates(source,plan=plan,m5_armed=m5_armed)
    return FoldResult(window,trial,training,sequence)

@dataclass(frozen=True)
class DevelopmentResult:
    study: WalkForwardStudy
    folds: tuple[FoldResult, ...]

    def __post_init__(self):
        if (type(self.study) is not WalkForwardStudy or type(self.folds) is not tuple
                or any(type(f) is not FoldResult for f in self.folds)
                or tuple(f.window for f in self.folds)!=self.study.development
                or len({f.trial.trial_id for f in self.folds})!=len(self.folds)
                or len({f.training.source_scope for f in self.folds})!=1):
            raise WalkForwardDenied("development registry mismatch")


def run_development(source, study, trials, *, m5_armed):
    if (type(study) is not WalkForwardStudy or type(trials) is not tuple
            or any(type(t) is not FrozenTrial for t in trials)
            or tuple(t.number for t in trials)!=tuple(f.number for f in study.development)
            or len({t.trial_id for t in trials})!=len(trials)):
        raise WalkForwardDenied("one explicit trial per development fold required")
    return DevelopmentResult(study,tuple(run_fold(source,w,t,m5_armed=m5_armed)
                        for w,t in zip(study.development,trials)))

def development_digest(result):
    if type(result) is not DevelopmentResult:
        raise WalkForwardDenied("exact development result required")
    return _digest([result.study.inventory_revision,result.study.universe_revision,
                    [[f.trial.trial_id,f.trial.training_digest,f.trial.profile.configuration_sha256,
                      f.trial.profile.code_git_sha,f.trial.frozen_at.isoformat(),
                      [t.isoformat() for t in f.window.score],
                      f.sequence.safe_summary(),
                      [[frame.cutoff_utc.isoformat(),frame.reason,
                        _typed(frame.private_inputs) if frame.private_inputs is not None else None]
                       for frame in f.sequence.private_frames]] for f in result.folds]])


@dataclass(frozen=True)
class HoldoutLock:
    development_sha256: str
    chosen_trial_id: str
    final_trial: FrozenTrial

    def __post_init__(self):
        if (type(self.development_sha256) is not str or not re.fullmatch("[a-f0-9]{64}",self.development_sha256)
                or type(self.chosen_trial_id) is not str or type(self.final_trial) is not FrozenTrial
                or not self.chosen_trial_id or self.chosen_trial_id==self.final_trial.trial_id):
            raise WalkForwardDenied("explicit final holdout lock required")


def lock_holdout(source, development, *, chosen_trial_id, final_trial_id, frozen_at):
    if type(development) is not DevelopmentResult:
        raise WalkForwardDenied("development result required")
    matches=tuple(f for f in development.folds if f.trial.trial_id==chosen_trial_id)
    if (len(matches)!=1 or any(f.trial.trial_id==final_trial_id for f in development.folds)
            or type(frozen_at) is not datetime or frozen_at.tzinfo is not timezone.utc
            or frozen_at<development.folds[-1].window.score[-1]+timedelta(seconds=development.study.holdout.horizon_seconds)):
        raise WalkForwardDenied("explicit development choice before holdout required")
    final=freeze_trial(training_evidence(source,development.study.holdout),trial_id=final_trial_id,
                      profile=matches[0].trial.profile,frozen_at=frozen_at)
    return HoldoutLock(development_digest(development),chosen_trial_id,final)

def run_holdout(source, development, lock, *, m5_armed):
    """Separate explicit execution, no optimization or automatic selection.
    A caller-supplied lock does not authenticate an untouched external holdout.
    """
    if type(lock) is not HoldoutLock or type(development) is not DevelopmentResult:
        raise WalkForwardDenied("exact final holdout lock required")
    expected=lock_holdout(source,development,chosen_trial_id=lock.chosen_trial_id,
                          final_trial_id=lock.final_trial.trial_id,frozen_at=lock.final_trial.frozen_at)
    if expected!=lock:
        raise WalkForwardDenied("development or final holdout freeze differs")
    if any(f.training.source_scope!=training_evidence(source,development.study.holdout).source_scope
           for f in development.folds):
        raise WalkForwardDenied("holdout source partition differs")
    return run_fold(source,development.study.holdout,lock.final_trial,m5_armed=m5_armed)

def _fold_report(fold):
    geometry=phase_geometry657(fold.sequence)
    summary=fold.sequence.safe_summary()
    return {
        "fold":fold.window.number,
        "training_frames":len(fold.window.train),
        "training_ready":fold.training.ready_frames,
        "training_blocked":fold.training.blocked_frames,
        "scoring_frames":summary["frames"],
        "evaluated_frames":summary["evaluated_frames"],
        "blocked_frames":summary["blocked_frames"],
        "requested_slots":geometry["requested_slots"],
        "unavailable_slots":geometry["unavailable_slots"],
        "phase_geometry_counts":geometry["geometry_counts"],
    }


def source_inventory_digest(source):
    if type(source) is not PinnedBacktestSource:
        raise WalkForwardDenied("pinned replay source required")
    return _digest([source.provider,source.instrument_id,source.exchange,source.price_basis.value,
                    source.source_snapshot_ids,[_typed(k) for k in source.keys],
                    [_typed(row) for row in source.rows]])


def walkforward_report(source, study, trials, lock, *, m5_armed):
    """Recompute the exact shared engine on every frozen cutoff.
    Never emit a return, win rate, fill or qualification from geometry counts.
    """
    dev=run_development(source,study,trials,m5_armed=m5_armed)
    final=run_holdout(source,dev,lock,m5_armed=m5_armed)
    development=tuple(_fold_report(f) for f in dev.folds)
    holdout=_fold_report(final)
    digest=_digest([source_inventory_digest(source),development_digest(dev),
                    lock.chosen_trial_id,lock.final_trial.trial_id,
                    lock.final_trial.training_digest,lock.final_trial.frozen_at.isoformat(),
                    [t.isoformat() for t in study.holdout.score],m5_armed,development,holdout])
    return {
        "schema":"mst.private.walkforward_candidate_review.v1",
        "development":development,"holdout":holdout,"private_evidence_sha256":digest,
        "source_rights_independently_attested":False,"untouched_holdout_independently_attested":False,
        "oos_qualified":False,"performance_measured":False,"production_qualified":False,
        "publication_allowed":False,"decision":"NO_TRADE","trade_orders":0,
    }


def verify_walkforward_report(report, source, study, trials, lock, *, m5_armed):
    actual=walkforward_report(source,study,trials,lock,m5_armed=m5_armed)
    if type(report) is not dict or report!=actual:
        raise WalkForwardDenied("walk-forward report cannot be reproduced")
    return actual
