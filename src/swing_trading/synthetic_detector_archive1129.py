"""Manifest-bound synthetic detector diagnostics; never provider or trade authority."""
from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256
import json
from typing import Callable, cast

from .detector_event_validation639 import EventCohort642, DetectorEvent639, SyntheticLabel640, CoverageWindow641, cohort642
from .unified_mode459 import _typed


def cohort1129(supplied: EventCohort642) -> EventCohort642:
    if type(supplied) is not EventCohort642:
        raise ValueError("MST_1129_TYPED_COHORT")
    supplied.scope.__post_init__()
    supplied.protocol.__post_init__()
    for row in cast(tuple[DetectorEvent639 | SyntheticLabel640 | CoverageWindow641,...],(*supplied.events,*supplied.labels,*supplied.coverage)):
        row.__post_init__()
    expected = cohort642(supplied.scope,supplied.protocol,supplied.as_of,
                         events=supplied.events,labels=supplied.labels,windows=supplied.coverage)
    if expected!=supplied:
        raise ValueError("MST_1129_REBUILT_SCORABLE_INVENTORY")
    return expected

from .detector_phase_validation649 import PhaseInventory651, PhaseRecord651, phase_inventory651, phase_history652


def phase1130(supplied: PhaseInventory651) -> PhaseInventory651:
    if type(supplied) is not PhaseInventory651:
        raise ValueError("MST_1130_TYPED_PHASE_INVENTORY")
    supplied.plan.__post_init__()
    for r in cast(tuple[PhaseRecord651 | CoverageWindow641,...],(*supplied.records,*supplied.coverage)):
        r.__post_init__()
    expected = phase_inventory651(supplied.plan,supplied.records,windows=supplied.coverage)
    if expected!=supplied:
        raise ValueError("MST_1130_REBUILT_PHASE_INVENTORY")
    phase_history652(expected)
    return expected

from .synthetic_manifest849 import _hex849


@dataclass(frozen=True)
class DetectorFixture1131:
    study: EventCohort642 | PhaseInventory651
    code_sha: str
    profile_sha: str
    synthetic_only: bool = True

    def __post_init__(self) -> None:
        if self.synthetic_only is not True or not _hex849(self.code_sha,40) or not _hex849(self.profile_sha,64):
            raise ValueError("MST_1131_EXPLICIT_SYNTHETIC_PROVENANCE")
        if isinstance(self.study,EventCohort642):
            c = cohort1129(self.study)
            if any((e.code_sha,e.profile_sha)!=(self.code_sha,self.profile_sha) for e in c.events):
                raise ValueError("MST_1131_EVENT_PROFILE")
        elif isinstance(self.study,PhaseInventory651):
            p = phase1130(self.study).plan
            if (p.code_sha,p.profile_sha)!=(self.code_sha,self.profile_sha):
                raise ValueError("MST_1131_PHASE_PROFILE")
        else:
            raise ValueError("MST_1131_EXACT_STUDY")


def fixture_bytes1131(fixture: DetectorFixture1131) -> bytes:
    if type(fixture) is not DetectorFixture1131:
        raise ValueError("MST_1131_TYPED_FIXTURE")
    fixture.__post_init__()
    encode = cast(Callable[[object],object],_typed)
    data = json.dumps(encode(fixture),ensure_ascii=True,separators=(",",":"),allow_nan=False).encode("utf-8")
    if not 1<=len(data)<=16777216:
        raise ValueError("MST_1131_BOUNDED_FIXTURE")
    return data

from .synthetic_manifest849 import Input855
from .synthetic_universe829 import Instrument829
from .detector_event_validation639 import EventScope639


def scope1132(fixture: DetectorFixture1131) -> EventScope639:
    s = fixture.study
    return s.scope if isinstance(s,EventCohort642) else s.plan.scope


@dataclass(frozen=True)
class DetectorArchive1132:
    fixture: DetectorFixture1131
    inputs: Input855

    def __post_init__(self) -> None:
        if type(self.inputs) is not Input855:
            raise ValueError("MST_1132_TYPED_INPUT")
        self.inputs.__post_init__()
        if self.inputs.dataset_bytes!=fixture_bytes1131(self.fixture):
            raise ValueError("MST_1132_EXACT_FIXTURE_BYTES")
        scope = scope1132(self.fixture)
        instrument = Instrument829(scope.instrument_id,scope.exchange)
        m = self.inputs.manifest.study
        if instrument not in m.universe or instrument in {i for i,_ in m.exclusions}:
            raise ValueError("MST_1132_ELIGIBLE_INSTRUMENT")

def protocol1133(archive: DetectorArchive1132) -> None:
    if type(archive) is not DetectorArchive1132:
        raise ValueError("MST_1133_TYPED_ARCHIVE")
    archive.__post_init__()
    f,m = archive.fixture,archive.inputs.manifest
    s,k = f.study,scope1132(f)
    if isinstance(s,EventCohort642):
        frozen,as_of,horizon,label = s.protocol.frozen_utc,s.as_of,s.protocol.horizon_seconds,s.protocol.protocol_id
        if any(max(l.target_utc,l.known_utc)>m.study.stop for l in s.labels):
            raise ValueError("MST_1133_LABEL_OUTSIDE_ARCHIVE")
    else:
        frozen,as_of,horizon,label = s.plan.frozen_utc,s.plan.as_of,s.plan.horizon_seconds,"phase-horizon"
    if not m.study.start<=frozen<=as_of<=m.study.stop or m.run.created_at>frozen:
        raise ValueError("MST_1133_CAUSAL_STUDY_WINDOW")
    variant = f"{k.variant.zone_id}/{k.variant.strategy.value}/{k.variant.variant_id}"
    if (m.run.code_sha,m.versions.parameters,m.versions.variant,m.versions.label,m.protocol.label_horizon_seconds)!=(f.code_sha,f.profile_sha,variant,label,horizon):
        raise ValueError("MST_1133_EXACT_MANIFEST_PROTOCOL")

from .detector_event_validation639 import match643


def _encoded1134(value: object) -> object:
    return cast(Callable[[object],object],_typed)(value)


def _sha1134(value: object) -> str:
    return sha256(json.dumps(_encoded1134(value),ensure_ascii=True,separators=(",",":"),allow_nan=False).encode("utf-8")).hexdigest()


def event_rows1134(supplied: EventCohort642) -> tuple[dict[str,object],...]:
    c = cohort1129(supplied)
    match = match643(c)
    by_event,by_label = dict(match.pairs),{j:i for i,j in match.pairs}
    rows: list[dict[str,object]] = []
    for i,e in enumerate(c.events):
        w = e.private_witness
        status = "MATCHED" if i in by_event else "UNRESOLVED" if i in match.unresolved_events else "FALSE_ALERT"
        rows.append({"kind":"detector_event","index":i,"event_id":w.event_id,
                     "observed_utc":e.observed_utc.isoformat(),"evidence_sha256":_sha1134(e),
                     "first_actionable_utc":None,"status":status,"matched_label_index":by_event.get(i)})
    for j,label in enumerate(c.labels):
        status = "MATCHED" if j in by_label else "UNRESOLVED" if j in match.unresolved_labels else "MISSED"
        rows.append({"kind":"synthetic_label","index":j,"label_id":label.label_id,
                     "target_utc":label.target_utc.isoformat(),"known_utc":label.known_utc.isoformat(),
                     "visible_at_cutoff":label.known_utc<=c.as_of,"status":status,
                     "matched_event_index":by_label.get(j),"evidence_sha256":_sha1134(label)})
    return tuple(rows)

from .detector_phase_validation649 import (SyntheticPhase649, PhaseObservation649,
                                           phase_times653, conversions654)


def phase_rows1135(supplied: PhaseInventory651) -> tuple[dict[str,object],...]:
    p = phase1130(supplied)
    histories = phase_history652(p)
    candidate = {r.setup:r for r in conversions654(p,SyntheticPhase649.CANDIDATE)}
    early = {r.setup:r for r in conversions654(p,SyntheticPhase649.EARLY)}
    rows: list[dict[str,object]] = []
    for r in p.records:
        rows.append({"kind":"phase_observation" if isinstance(r,PhaseObservation649) else "phase_invalidation",
                     "setup_id":r.setup.setup_id,"event_id":r.event_id,
                     "observed_utc":r.observed_utc.isoformat(),"evidence_sha256":_sha1134(r),
                     "first_actionable_utc":None,
                     "phase":r.phase.value if isinstance(r,PhaseObservation649) else None,
                     "invalidation_reason":None if isinstance(r,PhaseObservation649) else r.reason})
    for h in histories:
        rows.append({"kind":"setup_timeline","setup_id":h.setup.setup_id,
                     "timeline":_encoded1134(phase_times653(h)),
                     "candidate_conversion":_encoded1134(candidate[h.setup]),
                     "early_conversion":_encoded1134(early[h.setup]),"first_actionable_utc":None})
    return tuple(rows)

def coverage_rows1136(fixture: DetectorFixture1131) -> tuple[dict[str,object],...]:
    fixture.__post_init__()
    rows: list[dict[str,object]] = []
    for w in fixture.study.coverage:
        deficiencies = tuple(name for name,complete in
                            (("DETECTOR_INCOMPLETE",w.detector_complete),("LABELS_INCOMPLETE",w.labels_complete))
                            if not complete)
        rows.append({"symbol_day_id":w.symbol_day_id,"start_utc":w.start_utc.isoformat(),
                     "end_utc":w.end_utc.isoformat(),"detector_complete":w.detector_complete,
                     "labels_complete":w.labels_complete,"deficiencies":deficiencies,
                     "provider_error_verified":False,"evidence_sha256":_sha1134(w)})
    return tuple(rows)

from .detector_event_validation639 import report648
from .detector_phase_validation649 import phase_report658
from .synthetic_manifest849 import Artifact856, Kind856, Output857


def _artifact1137(kind: Kind856, name: str, payload: object) -> Artifact856:
    return Artifact856(kind,name,json.dumps(payload,ensure_ascii=True,sort_keys=True,
                                            separators=(",",":"),allow_nan=False).encode("utf-8"))


def output1137(archive: DetectorArchive1132, completed_at: datetime) -> Output857:
    protocol1133(archive)
    f = archive.fixture
    s = f.study
    if isinstance(s,EventCohort642):
        rows,metrics = event_rows1134(s),report648(s)
    else:
        rows,metrics = phase_rows1135(s),phase_report658(s)
    identity = {"input_digest":archive.inputs.digest,"fixture_sha256":archive.inputs.manifest.dataset.dataset_digest,
                "decision":"NO_TRADE","scope":"SYNTHETIC_DETECTOR_DIAGNOSTICS_ONLY"}
    event = _artifact1137(Kind856.EVENT,"detector-evidence",{**identity,"rows":rows})
    audit = _artifact1137(Kind856.AUDIT,"detector-coverage-audit",{**identity,"metrics":metrics,
                "coverage":coverage_rows1136(f),"event_rows":len(rows),
                "provider_error_inventory_modeled":False,"provider_error_free_verified":False,
                "historical_backtest_run":False,"out_of_sample_verified":False})
    counts = tuple((kind,int(kind in (Kind856.EVENT,Kind856.AUDIT))) for kind in Kind856)
    return Output857(archive.inputs,(event,audit),counts,completed_at)

def verify1138(archive: DetectorArchive1132, supplied: Output857) -> Output857:
    if type(supplied) is not Output857:
        raise ValueError("MST_1138_TYPED_DETECTOR_OUTPUT")
    supplied.__post_init__()
    if supplied.inputs!=archive.inputs:
        raise ValueError("MST_1138_EXACT_DETECTOR_INPUT")
    rebuilt = output1137(archive,supplied.completed_at)
    if rebuilt.digest!=supplied.digest or rebuilt!=supplied:
        raise ValueError("MST_1138_REBUILT_DETECTOR_ARCHIVE")
    return rebuilt
