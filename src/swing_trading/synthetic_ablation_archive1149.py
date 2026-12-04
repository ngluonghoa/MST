"""Synthetic A/B/C case-level comparison archive; never measured live performance."""
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from fractions import Fraction
import json

from .synthetic_ablation839 import (Ablation843, Mode840, Observation842, Trial842,
                                    Opportunity839, ablation_report848, _seconds845)


@dataclass(frozen=True)
class Support1149:
    case: Opportunity839
    incomplete_modes: tuple[Mode840,...]

    @property
    def comparable(self) -> bool:
        return not self.incomplete_modes


def support1149(a: Ablation843) -> tuple[Support1149,...]:
    if type(a) is not Ablation843:
        raise ValueError("MST_1149_TYPED_ABLATION")
    a.__post_init__()
    cells = {(t.case_id,t.mode):t for t in a.trials}
    return tuple(Support1149(c,tuple(m for m in Mode840 if cells[c.case_id,m].state is Observation842.INCOMPLETE))
                 for c in sorted(a.workload.cases,key=lambda x:x.case_id))

@dataclass(frozen=True)
class PairRow1150:
    case_id: str
    baseline: Mode840
    comparison: Mode840
    common: bool
    baseline_net_r: Fraction | None
    comparison_net_r: Fraction | None
    delta: Fraction | None
    disposition: str


def pairs1150(a: Ablation843) -> tuple[PairRow1150,...]:
    support = support1149(a)
    cells = {(t.case_id,t.mode):t for t in a.trials}
    modes = tuple(Mode840)
    return tuple(_pair1150(s,cells[s.case.case_id,b],cells[s.case.case_id,c])
                 for i,b in enumerate(modes) for c in modes[i+1:] for s in support)


def _pair1150(s: Support1149, b: Trial842, c: Trial842) -> PairRow1150:
    delta = None
    disposition = "COMMON_SUPPORT_EXCLUDED"
    if s.comparable:
        disposition = "OUTCOME_NOT_AVAILABLE"
        if b.net_r is not None and c.net_r is not None:
            delta = c.net_r-b.net_r
            disposition = "PAIRED_OUTCOME"
    return PairRow1150(s.case.case_id,b.mode,c.mode,s.comparable,b.net_r,c.net_r,delta,disposition)

@dataclass(frozen=True)
class Discordance1151:
    baseline: Mode840
    comparison: Mode840
    comparable: int
    baseline_only_correct: int
    comparison_only_correct: int
    both_correct: int
    neither_correct: int


def discordance1151(a: Ablation843) -> tuple[Discordance1151,...]:
    cases = tuple(s.case for s in support1149(a) if s.comparable)
    cells = {(t.case_id,t.mode):t for t in a.trials}
    modes = tuple(Mode840)
    return tuple(_discordance1151(cases,cells,b,c)
                 for i,b in enumerate(modes) for c in modes[i+1:])


def _discordance1151(cases: tuple[Opportunity839,...], cells: dict[tuple[str,Mode840],Trial842],
                     b: Mode840,c: Mode840) -> Discordance1151:
    paired = tuple(((cells[k.case_id,b].first_alert is not None)==k.target,
                    (cells[k.case_id,c].first_alert is not None)==k.target) for k in cases)
    return Discordance1151(b,c,len(paired),paired.count((True,False)),paired.count((False,True)),
                           paired.count((True,True)),paired.count((False,False)))

@dataclass(frozen=True)
class LatencyRow1152:
    case_id: str
    baseline: Mode840
    comparison: Mode840
    delta_seconds: Fraction


def latency1152(a: Ablation843) -> tuple[LatencyRow1152,...]:
    cells = {(t.case_id,t.mode):t for t in a.trials}
    modes = tuple(Mode840)
    rows: list[LatencyRow1152] = []
    for s in support1149(a):
        if not s.comparable or not s.case.target:
            continue
        clocks = {m:cells[s.case.case_id,m].first_alert for m in modes}
        if any(t is None for t in clocks.values()):
            continue
        for i,b in enumerate(modes):
            for c in modes[i+1:]:
                left,right = clocks[b],clocks[c]
                if left is not None and right is not None:
                    rows.append(LatencyRow1152(s.case.case_id,b,c,_seconds845(left,right)))
    return tuple(rows)

@dataclass(frozen=True)
class ResourceDelta1153:
    baseline: Mode840
    comparison: Mode840
    attempts: int
    request_delta: int
    elapsed_ms_delta: int
    scan_delta: int
    incomplete_delta: int


def resources1153(a: Ablation843) -> tuple[ResourceDelta1153,...]:
    report = ablation_report848(a)
    rows = report.resources
    return tuple(ResourceDelta1153(b.mode,c.mode,b.attempts,c.requests-b.requests,
                                  c.elapsed_ms-b.elapsed_ms,c.scans-b.scans,c.incomplete-b.incomplete)
                 for i,b in enumerate(rows) for c in rows[i+1:])

from .synthetic_experiment709 import BootstrapPolicy716, nominal_mean_interval716


@dataclass(frozen=True)
class Uncertainty1154:
    baseline: Mode840
    comparison: Mode840
    supported: int
    mean_delta: Fraction | None
    nominal_interval: tuple[Fraction,Fraction] | None
    iid_assumption_verified: bool = False


def uncertainty1154(a: Ablation843, policy: BootstrapPolicy716) -> tuple[Uncertainty1154,...]:
    if type(policy) is not BootstrapPolicy716:
        raise ValueError("MST_1154_TYPED_BOOTSTRAP")
    policy.__post_init__()
    rows = pairs1150(a)
    report = ablation_report848(a)
    result: list[Uncertainty1154] = []
    for p in report.paired:
        values = tuple(r.delta for r in rows if r.baseline is p.baseline and r.comparison is p.comparison and r.delta is not None)
        mean = sum(values,Fraction(0))/len(values) if values else None
        if (len(values),mean)!=(p.comparable_outcomes,p.mean_delta):
            raise ValueError("MST_1154_EXACT_PAIRED_METRICS")
        interval = nominal_mean_interval716(values,policy) if values else None
        result.append(Uncertainty1154(p.baseline,p.comparison,len(values),mean,interval))
    return tuple(result)

from .synthetic_manifest849 import Input855
from .synthetic_portfolio669 import _encode678


def fixture_bytes1155(a: Ablation843, policy: BootstrapPolicy716) -> bytes:
    support1149(a)
    if type(policy) is not BootstrapPolicy716:
        raise ValueError("MST_1155_TYPED_POLICY")
    policy.__post_init__()
    workload = asdict(a.workload)
    workload["cases"] = tuple(asdict(c) for c in sorted(a.workload.cases,key=lambda c:c.case_id))
    trials = tuple(asdict(t) for t in sorted(a.trials,key=lambda t:(t.mode.value,t.case_id)))
    data = json.dumps((workload,trials,asdict(policy)),default=_encode678,sort_keys=True,separators=(",",":")).encode("utf-8")
    if not 1<=len(data)<=16777216:
        raise ValueError("MST_1155_BOUNDED_FIXTURE_BYTES")
    return data


@dataclass(frozen=True)
class AblationArchive1155:
    ablation: Ablation843
    policy: BootstrapPolicy716
    inputs: Input855

    def __post_init__(self) -> None:
        if type(self.inputs) is not Input855:
            raise ValueError("MST_1155_TYPED_INPUT")
        self.inputs.__post_init__()
        if self.inputs.dataset_bytes!=fixture_bytes1155(self.ablation,self.policy):
            raise ValueError("MST_1155_EXACT_FIXTURE_BYTES")

def scope1156(archive: AblationArchive1155) -> None:
    if type(archive) is not AblationArchive1155:
        raise ValueError("MST_1156_TYPED_ARCHIVE")
    archive.__post_init__()
    m = archive.inputs.manifest
    w = archive.ablation.workload
    if m.dataset.provider_id!="MST_SYNTHETIC_ABC" or m.protocol.seed!=archive.policy.seed:
        raise ValueError("MST_1156_EXACT_SYNTHETIC_PROVIDER_SEED")
    if m.protocol.benchmarks!=tuple(sorted(k.value for k in Mode840)):
        raise ValueError("MST_1156_EXACT_ABC_COMPARATORS")
    if m.versions.label!=w.label_policy or not {"source-policy:"+w.source_policy,"cost-policy:"+w.cost_policy}<=set(m.protocol.limitations):
        raise ValueError("MST_1156_SHARED_POLICIES")
    _cases1156(archive)


def _cases1156(archive: AblationArchive1155) -> None:
    m = archive.inputs.manifest
    w = archive.ablation.workload
    universe = set(m.study.universe)-{i for i,_ in m.study.exclusions}
    for c in w.cases:
        if c.instrument not in universe:
            raise ValueError("MST_1156_ELIGIBLE_INSTRUMENT")
        if not m.study.start<=c.decision_at<c.label_end<=c.label_known_at<=w.report_at<=m.study.stop:
            raise ValueError("MST_1156_EXACT_STUDY_CLOCK")
        if c.label_end-c.decision_at!=timedelta(seconds=m.protocol.label_horizon_seconds):
            raise ValueError("MST_1156_EXACT_LABEL_HORIZON")

from .synthetic_manifest849 import Artifact856, Kind856, Output857


def _artifact1157(kind: Kind856, name: str, payload: object) -> Artifact856:
    return Artifact856(kind,name,json.dumps(payload,default=_encode678,sort_keys=True,
                                            separators=(",",":")).encode("utf-8"))


def output1157(archive: AblationArchive1155, completed_at: datetime) -> Output857:
    scope1156(archive)
    a = archive.ablation
    report = ablation_report848(a)
    identity = {"input_digest":archive.inputs.digest,"decision":"NO_TRADE",
                "scope":"SYNTHETIC_ABC_OBSERVATION_MATRIX_ONLY"}
    event = _artifact1157(Kind856.EVENT,"abc-case-evidence",{**identity,
                "support":[asdict(r) for r in support1149(a)],
                "trials":[asdict(r) for r in sorted(a.trials,key=lambda t:(t.mode.value,t.case_id))],
                "paired":[asdict(r) for r in pairs1150(a)],"latency":[asdict(r) for r in latency1152(a)]})
    audit = _artifact1157(Kind856.AUDIT,"abc-comparison-audit",{**identity,
                "report":asdict(report),"discordance":[asdict(r) for r in discordance1151(a)],
                "resource_deltas":[asdict(r) for r in resources1153(a)],
                "uncertainty":[asdict(r) for r in uncertainty1154(a,archive.policy)],
                "real_performance_measured":False,"historical_backtest_run":False,
                "holdout_verified":False,"actual_detector_execution_verified":False})
    counts = tuple((k,int(k in (Kind856.EVENT,Kind856.AUDIT))) for k in Kind856)
    return Output857(archive.inputs,(event,audit),counts,completed_at)

def verify1158(archive: AblationArchive1155, supplied: Output857) -> Output857:
    if type(supplied) is not Output857:
        raise ValueError("MST_1158_TYPED_ABC_OUTPUT")
    supplied.__post_init__()
    if supplied.inputs!=archive.inputs:
        raise ValueError("MST_1158_EXACT_ABC_INPUT")
    expected = output1157(archive,supplied.completed_at)
    if expected!=supplied or expected.digest!=supplied.digest:
        raise ValueError("MST_1158_EXACT_ABC_REBUILD")
    return expected
