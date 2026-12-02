"""§839–848 matched synthetic A/B/C ablation, no real performance or trade authority."""
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum
from fractions import Fraction
from hashlib import sha256
import json
from .replay import require_utc
from .synthetic_portfolio669 import _encode678
from .synthetic_universe829 import Instrument829


def _id839(value: str) -> bool:
    return type(value) is str and bool(value.strip()) and len(value)<=256


@dataclass(frozen=True)
class Opportunity839:
    case_id: str
    instrument: Instrument829
    decision_at: datetime
    label_end: datetime
    label_known_at: datetime
    target: bool
    source_snapshot: str

    def __post_init__(self) -> None:
        if type(self.instrument) is not Instrument829 or not _id839(self.case_id):
            raise ValueError("MST_839_EXACT_OPPORTUNITY")
        self.instrument.__post_init__()
        for at in (self.decision_at,self.label_end,self.label_known_at):
            require_utc(at)
        if not self.decision_at<self.label_end<=self.label_known_at:
            raise ValueError("MST_839_CAUSAL_LABEL")
        if type(self.target) is not bool or not _id839(self.source_snapshot):
            raise ValueError("MST_839_EXACT_LABEL_AND_SOURCE")

class Mode840(str, Enum):
    A_M30 = "A_M30"
    B_M15 = "B_M15"
    C_M15_ARMED_M5 = "C_M15_ARMED_M5"


@dataclass(frozen=True)
class Workload840:
    cases: tuple[Opportunity839,...]
    report_at: datetime
    label_policy: str
    source_policy: str
    cost_policy: str

    def __post_init__(self) -> None:
        require_utc(self.report_at)
        if not all(_id839(x) for x in (self.label_policy,self.source_policy,self.cost_policy)):
            raise ValueError("MST_840_EXACT_SHARED_POLICIES")
        if type(self.cases) is not tuple or not 1<=len(self.cases)<=8192:
            raise ValueError("MST_840_BOUNDED_WORKLOAD")
        for case in self.cases:
            if type(case) is not Opportunity839:
                raise ValueError("MST_840_EXACT_CASE")
            case.__post_init__()
        if len({c.case_id for c in self.cases})!=len(self.cases):
            raise ValueError("MST_840_UNIQUE_CASE_ID")
        if any(c.label_known_at>self.report_at for c in self.cases):
            raise ValueError("MST_840_LABEL_NOT_YET_OBSERVED")

@dataclass(frozen=True)
class Scan841:
    frame_minutes: int
    at: datetime
    armed_at: datetime | None = None

    def __post_init__(self) -> None:
        require_utc(self.at)
        if type(self.frame_minutes) is not int or self.frame_minutes not in (5,15,30):
            raise ValueError("MST_841_EXACT_FRAME")
        if self.armed_at is not None:
            require_utc(self.armed_at)
        if self.frame_minutes==5:
            if self.armed_at is None or self.armed_at>=self.at:
                raise ValueError("MST_841_M5_REQUIRES_PRIOR_ARM")
        elif self.armed_at is not None:
            raise ValueError("MST_841_ARM_ONLY_FOR_M5")


def scans841(mode: Mode840, scans: tuple[Scan841,...], case: Opportunity839) -> None:
    if type(mode) is not Mode840 or type(scans) is not tuple or len(scans)>4096:
        raise ValueError("MST_841_BOUNDED_MODE_SCANS")
    allowed = {Mode840.A_M30:{30},Mode840.B_M15:{15},Mode840.C_M15_ARMED_M5:{15,5}}[mode]
    previous: datetime | None = None
    for s in scans:
        if type(s) is not Scan841:
            raise ValueError("MST_841_EXACT_SCAN")
        s.__post_init__()
        if s.frame_minutes not in allowed or not case.decision_at<=s.at<case.label_end:
            raise ValueError("MST_841_MODE_AND_WINDOW")
        if previous is not None and s.at<=previous:
            raise ValueError("MST_841_ORDERED_SCAN_TIMES")
        if s.armed_at is not None and s.armed_at<case.decision_at:
            raise ValueError("MST_841_ARM_OUTSIDE_SCOPE")
        previous = s.at

class Observation842(str, Enum):
    COMPLETE = "COMPLETE"
    INCOMPLETE = "INCOMPLETE"


@dataclass(frozen=True)
class Trial842:
    mode: Mode840
    case_id: str
    source_snapshot: str
    state: Observation842
    scans: tuple[Scan841,...]
    first_alert: datetime | None
    requests: int
    elapsed_ms: int
    net_r: Fraction | None

    def __post_init__(self) -> None:
        if type(self.mode) is not Mode840 or type(self.state) is not Observation842:
            raise ValueError("MST_842_EXACT_TRIAL_MODE")
        if not _id839(self.case_id) or not _id839(self.source_snapshot):
            raise ValueError("MST_842_EXACT_TRIAL_ID")
        if any(type(x) is not int or x<0 for x in (self.requests,self.elapsed_ms)):
            raise ValueError("MST_842_EXACT_RESOURCE_COUNTS")
        if self.net_r is not None and type(self.net_r) is not Fraction:
            raise ValueError("MST_842_EXACT_NET_R")
        if self.first_alert is not None:
            require_utc(self.first_alert)
        if self.state is Observation842.INCOMPLETE and (self.first_alert is not None or self.net_r is not None):
            raise ValueError("MST_842_NO_INCOMPLETE_OUTCOME")
        if self.net_r is not None and self.first_alert is None:
            raise ValueError("MST_842_OUTCOME_REQUIRES_ALERT")

@dataclass(frozen=True)
class Ablation843:
    workload: Workload840
    trials: tuple[Trial842,...]

    def __post_init__(self) -> None:
        if type(self.workload) is not Workload840:
            raise ValueError("MST_843_EXACT_WORKLOAD")
        self.workload.__post_init__()
        _matrix843(self)


def _trial843(t: Trial842, case: Opportunity839) -> None:
    t.__post_init__()
    scans841(t.mode,t.scans,case)
    if t.source_snapshot!=case.source_snapshot:
        raise ValueError("MST_843_IDENTICAL_SOURCE")
    if t.first_alert is not None and t.first_alert not in {s.at for s in t.scans}:
        raise ValueError("MST_843_ALERT_REQUIRES_SCAN")
    if t.state is Observation842.COMPLETE and not t.scans:
        raise ValueError("MST_843_COMPLETE_REQUIRES_SCAN")


def _matrix843(a: Ablation843) -> None:
    cases = {c.case_id:c for c in a.workload.cases}
    if type(a.trials) is not tuple or len(a.trials)!=3*len(cases):
        raise ValueError("MST_843_COMPLETE_MATRIX")
    seen: set[tuple[Mode840,str]] = set()
    for t in a.trials:
        if type(t) is not Trial842 or t.case_id not in cases:
            raise ValueError("MST_843_EXACT_TRIAL")
        _trial843(t,cases[t.case_id])
        key = t.mode,t.case_id
        if key in seen:
            raise ValueError("MST_843_UNIQUE_MATRIX_CELL")
        seen.add(key)

@dataclass(frozen=True)
class Quality844:
    mode: Mode840
    requested: int
    comparable: int
    true_alerts: int
    false_alerts: int
    missed: int
    true_negatives: int
    precision: Fraction | None
    recall: Fraction | None


def _common844(a: Ablation843) -> set[str]:
    return {c.case_id for c in a.workload.cases}-{t.case_id for t in a.trials
                if t.state is Observation842.INCOMPLETE}


def _quality844(a: Ablation843, mode: Mode840, ids: set[str]) -> Quality844:
    targets = {c.case_id:c.target for c in a.workload.cases}
    rows = tuple(t for t in a.trials if t.mode is mode and t.case_id in ids)
    tp = sum(targets[t.case_id] and t.first_alert is not None for t in rows)
    fp = sum(not targets[t.case_id] and t.first_alert is not None for t in rows)
    fn = sum(targets[t.case_id] and t.first_alert is None for t in rows)
    tn = len(rows)-tp-fp-fn
    return Quality844(mode,len(a.workload.cases),len(rows),tp,fp,fn,tn,
                      Fraction(tp,tp+fp) if tp+fp else None,Fraction(tp,tp+fn) if tp+fn else None)


def quality844(a: Ablation843) -> tuple[Quality844,...]:
    if type(a) is not Ablation843:
        raise ValueError("MST_844_EXACT_ABLATION")
    a.__post_init__()
    ids = _common844(a)
    return tuple(_quality844(a,m,ids) for m in Mode840)

@dataclass(frozen=True)
class Latency845:
    mode: Mode840
    matched_true_alerts: int
    mean_seconds: Fraction | None
    earliest_seconds: Fraction | None
    latest_seconds: Fraction | None


def _seconds845(start: datetime, stop: datetime) -> Fraction:
    d = stop-start
    return Fraction(d.days*86400+d.seconds)+Fraction(d.microseconds,1000000)


def _matched845(a: Ablation843) -> set[str]:
    true_ids = {c.case_id for c in a.workload.cases if c.target}
    return (_common844(a)&true_ids)-{t.case_id for t in a.trials if t.first_alert is None}


def latency845(a: Ablation843) -> tuple[Latency845,...]:
    if type(a) is not Ablation843:
        raise ValueError("MST_845_EXACT_ABLATION")
    a.__post_init__()
    ids = _matched845(a)
    cases = {c.case_id:c for c in a.workload.cases}
    result = []
    for m in Mode840:
        values = tuple(_seconds845(cases[t.case_id].decision_at,t.first_alert)
                       for t in a.trials if t.mode is m and t.case_id in ids and t.first_alert is not None)
        result.append(Latency845(m,len(values),sum(values,Fraction(0))/len(values) if values else None,
                                 min(values) if values else None,max(values) if values else None))
    return tuple(result)

@dataclass(frozen=True)
class Resource846:
    mode: Mode840
    attempts: int
    incomplete: int
    requests: int
    elapsed_ms: int
    scans: int
    m5_scans: int


def _resource846(a: Ablation843, mode: Mode840) -> Resource846:
    rows = tuple(t for t in a.trials if t.mode is mode)
    return Resource846(mode,len(rows),sum(t.state is Observation842.INCOMPLETE for t in rows),
                       sum(t.requests for t in rows),sum(t.elapsed_ms for t in rows),
                       sum(len(t.scans) for t in rows),
                       sum(s.frame_minutes==5 for t in rows for s in t.scans))


def resources846(a: Ablation843) -> tuple[Resource846,...]:
    if type(a) is not Ablation843:
        raise ValueError("MST_846_EXACT_ABLATION")
    a.__post_init__()
    return tuple(_resource846(a,m) for m in Mode840)

@dataclass(frozen=True)
class Paired847:
    baseline: Mode840
    comparison: Mode840
    comparable_outcomes: int
    mean_delta: Fraction | None
    positive: int
    negative: int
    unchanged: int


def _pair847(a: Ablation843, base: Mode840, other: Mode840) -> Paired847:
    ids = _common844(a)
    rows = {(t.mode,t.case_id):t.net_r for t in a.trials if t.case_id in ids}
    deltas = []
    for key in sorted(ids):
        left,right = rows[base,key],rows[other,key]
        if left is not None and right is not None:
            deltas.append(right-left)
    return Paired847(base,other,len(deltas),sum(deltas,Fraction(0))/len(deltas) if deltas else None,
                     sum(d>0 for d in deltas),sum(d<0 for d in deltas),sum(d==0 for d in deltas))


def paired847(a: Ablation843) -> tuple[Paired847,...]:
    if type(a) is not Ablation843:
        raise ValueError("MST_847_EXACT_ABLATION")
    a.__post_init__()
    modes = tuple(Mode840)
    return tuple(_pair847(a,x,y) for i,x in enumerate(modes) for y in modes[i+1:])

@dataclass(frozen=True)
class AblationReport848:
    quality: tuple[Quality844,...]
    latency: tuple[Latency845,...]
    resources: tuple[Resource846,...]
    paired: tuple[Paired847,...]
    evidence_digest: str
    scope: str = "SYNTHETIC_MATCHED_ABLATION_ONLY"
    measured_real_performance: bool = False
    decision: str = "NO_TRADE"


def ablation_report848(a: Ablation843) -> AblationReport848:
    if type(a) is not Ablation843:
        raise ValueError("MST_848_EXACT_ABLATION")
    a.__post_init__()
    workload = asdict(a.workload)
    workload["cases"] = tuple(asdict(c) for c in sorted(a.workload.cases,key=lambda c:c.case_id))
    trials = tuple(asdict(t) for t in sorted(a.trials,key=lambda t:(t.mode.value,t.case_id)))
    digest = sha256(json.dumps((workload,trials),default=_encode678,sort_keys=True,
                              separators=(",",":")).encode("utf-8")).hexdigest()
    return AblationReport848(quality844(a),latency845(a),resources846(a),paired847(a),digest)
