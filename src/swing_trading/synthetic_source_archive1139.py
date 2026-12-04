"""Synthetic source-probe fault archive; no live adapter, source rights or market authority."""
from dataclasses import asdict, dataclass
from datetime import datetime
from enum import Enum
from hashlib import sha256
import json

from .replay import require_utc
from .source_capability_evidence import ProbeEndpoint, ProbeState, SourceCapabilityObservation, summarize_source_capability
from .synthetic_manifest849 import _id849


class Fault1139(str,Enum):
    DOWNSTREAM = "DOWNSTREAM_UNAVAILABLE"
    OTHER = "UNCLASSIFIED_ERROR"
    EMPTY = "RETURNED_EMPTY"
    MALFORMED = "MALFORMED_FIXTURE_RESPONSE"


@dataclass(frozen=True)
class ProbeFixture1139:
    probe_id: str
    symbol: str
    venue: str
    endpoint: ProbeEndpoint
    checked_at: datetime
    fault: Fault1139
    synthetic_only: bool = True

    def __post_init__(self) -> None:
        require_utc(self.checked_at)
        if not _id849(self.probe_id) or self.symbol!="MSTFIXTURE" or self.venue not in ("HOSE","HNX","UPCOM"):
            raise ValueError("MST_1139_SYNTHETIC_PROBE_SCOPE")
        if type(self.endpoint) is not ProbeEndpoint or type(self.fault) is not Fault1139 or self.synthetic_only is not True:
            raise ValueError("MST_1139_EXACT_FIXTURE_KIND")
        if self.endpoint is ProbeEndpoint.DNSE_DAY and self.fault in (Fault1139.DOWNSTREAM,Fault1139.OTHER):
            raise ValueError("MST_1139_UNSUPPORTED_ENDPOINT_FAULT")


def payload1139(probe: ProbeFixture1139) -> dict[str,object]:
    probe.__post_init__()
    if probe.fault is Fault1139.DOWNSTREAM:
        return {"status":"error","data":None,"error":{"code":"DOWNSTREAM_UNAVAILABLE"}}
    if probe.fault is Fault1139.OTHER:
        return {"status":"error","error":{"code":"SYNTHETIC_UNKNOWN_FAILURE"}}
    if probe.endpoint is ProbeEndpoint.DNSE_DAY:
        return {"data":{k:[] for k in ("t","o","h","l","c","v")}} if probe.fault is Fault1139.EMPTY else {"data":{}}
    key = "stocks" if probe.endpoint is ProbeEndpoint.SSI_DAILY else "ticks"
    return {"status":"ok","data":{key:[]}} if probe.fault is Fault1139.EMPTY else {"status":"ok","data":{}}

from .synthetic_manifest849 import _digest849


@dataclass(frozen=True)
class ProbeResult1140:
    fixture: ProbeFixture1139
    response_digest: str
    observation: SourceCapabilityObservation | None
    parser_failure: str | None


def replay1140(probe: ProbeFixture1139) -> ProbeResult1140:
    body = payload1139(probe)
    digest = _digest849(body)
    try:
        observed = summarize_source_capability(probe.endpoint,body,symbol=probe.symbol,checked_at_utc=probe.checked_at)
    except (TypeError,ValueError):
        if probe.fault is not Fault1139.MALFORMED:
            raise
        return ProbeResult1140(probe,digest,None,"FIXTURE_RESPONSE_REJECTED")
    expected = {Fault1139.DOWNSTREAM:ProbeState.DOWNSTREAM_UNAVAILABLE,
                Fault1139.OTHER:ProbeState.UNCLASSIFIED_ERROR,Fault1139.EMPTY:ProbeState.RETURNED_EMPTY}
    if observed.state is not expected.get(probe.fault) or observed.observed_rows!=0:
        raise ValueError("MST_1140_CLASSIFIER_OUTCOME_DRIFT")
    return ProbeResult1140(probe,digest,observed,None)

@dataclass(frozen=True)
class ProbePlan1141:
    attempts: tuple[ProbeFixture1139,...]
    start: datetime
    stop: datetime

    def __post_init__(self) -> None:
        require_utc(self.start)
        require_utc(self.stop)
        if self.start>=self.stop or type(self.attempts) is not tuple or not 1<=len(self.attempts)<=4096:
            raise ValueError("MST_1141_BOUNDED_ATTEMPT_PLAN")
        for p in self.attempts:
            if type(p) is not ProbeFixture1139 or not self.start<=p.checked_at<self.stop:
                raise ValueError("MST_1141_ATTEMPT_SCOPE")
            p.__post_init__()
        keys = tuple((p.checked_at,p.probe_id) for p in self.attempts)
        if keys!=tuple(sorted(keys)) or len({p.probe_id for p in self.attempts})!=len(keys):
            raise ValueError("MST_1141_CANONICAL_UNIQUE_ATTEMPTS")


def inventory1141(plan: ProbePlan1141) -> tuple[ProbeResult1140,...]:
    plan.__post_init__()
    return tuple(replay1140(p) for p in plan.attempts)

@dataclass(frozen=True)
class SourceError1142:
    probe_id: str
    endpoint: ProbeEndpoint
    checked_at: datetime
    response_digest: str
    failure_class: str
    provider_error_authenticated: bool = False


def errors1142(rows: tuple[ProbeResult1140,...]) -> tuple[SourceError1142,...]:
    out: list[SourceError1142] = []
    for r in rows:
        if replay1140(r.fixture)!=r:
            raise ValueError("MST_1142_REBUILT_PROBE_OUTCOME")
        if r.observation is not None and r.observation.state is ProbeState.RETURNED_EMPTY:
            continue
        reason = r.parser_failure if r.observation is None else r.observation.state.value
        if reason is None:
            raise ValueError("MST_1142_EXPLICIT_FAILURE_CLASS")
        out.append(SourceError1142(r.fixture.probe_id,r.fixture.endpoint,r.fixture.checked_at,r.response_digest,reason))
    return tuple(out)

@dataclass(frozen=True)
class ProbeCounts1143:
    attempts: int
    downstream: int
    unclassified: int
    parser_rejected: int
    empty: int


def counts1143(rows: tuple[ProbeResult1140,...]) -> ProbeCounts1143:
    errors = errors1142(rows)
    counts = ProbeCounts1143(len(rows),sum(e.failure_class=="DOWNSTREAM_UNAVAILABLE" for e in errors),
        sum(e.failure_class=="UNCLASSIFIED_ERROR" for e in errors),
        sum(e.failure_class=="FIXTURE_RESPONSE_REJECTED" for e in errors),
        sum(r.observation is not None and r.observation.state is ProbeState.RETURNED_EMPTY for r in rows))
    if counts.attempts!=counts.downstream+counts.unclassified+counts.parser_rejected+counts.empty:
        raise ValueError("MST_1143_EXACT_ATTEMPT_RECONCILIATION")
    return counts

@dataclass(frozen=True)
class EndpointCounts1144:
    endpoint: ProbeEndpoint
    counts: ProbeCounts1143


def endpoint_counts1144(rows: tuple[ProbeResult1140,...]) -> tuple[EndpointCounts1144,...]:
    grouped = tuple(EndpointCounts1144(e,counts1143(tuple(r for r in rows if r.fixture.endpoint is e)))
                    for e in ProbeEndpoint if any(r.fixture.endpoint is e for r in rows))
    total = counts1143(rows)
    if sum(g.counts.attempts for g in grouped)!=total.attempts:
        raise ValueError("MST_1144_EXACT_ENDPOINT_DENOMINATOR")
    return grouped

from .synthetic_manifest849 import Input855
from .synthetic_portfolio669 import _encode678


def fixture_bytes1145(plan: ProbePlan1141) -> bytes:
    if type(plan) is not ProbePlan1141:
        raise ValueError("MST_1145_TYPED_PLAN")
    plan.__post_init__()
    data = json.dumps(asdict(plan),default=_encode678,sort_keys=True,separators=(",",":")).encode("utf-8")
    if not 1<=len(data)<=16777216:
        raise ValueError("MST_1145_BOUNDED_FIXTURE")
    return data


@dataclass(frozen=True)
class SourceArchive1145:
    plan: ProbePlan1141
    inputs: Input855

    def __post_init__(self) -> None:
        if type(self.inputs) is not Input855:
            raise ValueError("MST_1145_TYPED_INPUT")
        self.inputs.__post_init__()
        if self.inputs.dataset_bytes!=fixture_bytes1145(self.plan):
            raise ValueError("MST_1145_EXACT_FIXTURE_BYTES")

from .synthetic_universe829 import Instrument829


def scope1146(archive: SourceArchive1145) -> None:
    if type(archive) is not SourceArchive1145:
        raise ValueError("MST_1146_TYPED_ARCHIVE")
    archive.__post_init__()
    p,m = archive.plan,archive.inputs.manifest
    if m.dataset.provider_id!="MST_SYNTHETIC_SOURCE_FAULTS":
        raise ValueError("MST_1146_FIXTURE_PROVIDER_ONLY")
    if not m.study.start<=p.start<p.stop<=m.study.stop or m.run.created_at>p.start:
        raise ValueError("MST_1146_EXACT_STUDY_CLOCK")
    instruments = {Instrument829(a.symbol,a.venue) for a in p.attempts}
    if not instruments<=set(m.study.universe) or instruments&{i for i,_ in m.study.exclusions}:
        raise ValueError("MST_1146_ELIGIBLE_SYNTHETIC_SCOPE")

from .synthetic_manifest849 import Artifact856,Kind856,Output857


def _artifact1147(kind: Kind856, name: str, payload: object) -> Artifact856:
    return Artifact856(kind,name,json.dumps(payload,default=_encode678,sort_keys=True,
                                            separators=(",",":")).encode("utf-8"))


def output1147(archive: SourceArchive1145, completed_at: datetime) -> Output857:
    scope1146(archive)
    rows = inventory1141(archive.plan)
    errors = errors1142(rows)
    identity = {"input_digest":archive.inputs.digest,"decision":"NO_TRADE",
                "scope":"SYNTHETIC_SOURCE_FAULT_REPLAY_ONLY","source_rights_verified":False}
    artifacts = tuple(_artifact1147(Kind856.SOURCE_ERROR,f"source-error-{i}",{**identity,"error":asdict(e)})
                      for i,e in enumerate(errors))
    audit = _artifact1147(Kind856.AUDIT,"source-fault-replay-audit",{**identity,
                "counts":asdict(counts1143(rows)),"endpoints":[asdict(r) for r in endpoint_counts1144(rows)],
                "attempts":[{"probe_id":r.fixture.probe_id,"response_digest":r.response_digest,
                             "state":r.observation.state if r.observation is not None else r.parser_failure}
                            for r in rows],
                "live_provider_error_authenticated":False,"historical_backtest_run":False,
                "usable_market_coverage_verified":False})
    artifacts += (audit,)
    counts = tuple((kind,sum(a.kind is kind for a in artifacts)) for kind in Kind856)
    return Output857(archive.inputs,artifacts,counts,completed_at)

def verify1148(archive: SourceArchive1145, supplied: Output857) -> Output857:
    if type(supplied) is not Output857:
        raise ValueError("MST_1148_TYPED_SOURCE_OUTPUT")
    supplied.__post_init__()
    if supplied.inputs!=archive.inputs:
        raise ValueError("MST_1148_EXACT_SOURCE_INPUT")
    rebuilt = output1147(archive,supplied.completed_at)
    if rebuilt.artifacts!=supplied.artifacts or rebuilt.digest!=supplied.digest:
        raise ValueError("MST_1148_REBUILT_SOURCE_FAULT_ARCHIVE")
    return rebuilt
