"""§589 explicit independent variant inventory for the shared candidate engine."""
from dataclasses import dataclass
from datetime import datetime
from typing import Callable, Protocol, cast

from .b4_strict548 import B4StrictPlan548
from .b5_strict561 import B5StrictPlan561
from .b6_strict569 import B6StrictIngredient569
from .candidate_rf599 import RFRef599, TARGETS599, frame599, target599
from .market_data import Timeframe
from .phase_input_routing369 import RoutedPhaseInputs
from .zone_manifest_v03 import PHASES
from .contracts import DecisionStatus, Strategy, ZONE_IDS
from .engine import BaselineEnginePreview375, BaselinePreviewRequest375, BaselineZonePreview375, evaluate_baseline_preview
from .private_multitf_readiness import BaselineResolvedInputs
from .zone_manifest_v03 import MANIFESTS


@dataclass(frozen=True)
class VariantKey589:
    zone_id: str
    strategy: Strategy
    variant_id: str

    def __post_init__(self) -> None:
        if (type(self.zone_id) is not str or self.zone_id not in MANIFESTS
                or type(self.strategy) is not Strategy or type(self.variant_id) is not str
                or self.variant_id not in MANIFESTS[self.zone_id].variants):
            raise ValueError("MST_589_EXACT_VARIANT_KEY")


@dataclass(frozen=True)
class VariantRow589:
    key: VariantKey589
    private_row: BaselineZonePreview375 | None
    reason: str
    private_request: BaselinePreviewRequest375|None = None
    private_inputs599: BaselineResolvedInputs|None = None
    private_target599: RFRef599|None = None
    private_request627: BaselinePreviewRequest375|None = None


@dataclass(frozen=True)
class VariantInventory589:
    as_of_utc: datetime
    rows: tuple[VariantRow589, ...]

    @property
    def action_eligible(self) -> bool:
        return False


def keys589() -> tuple[VariantKey589, ...]:
    return tuple(VariantKey589(z,s,v) for s in Strategy for z in ZONE_IDS
                 for v in MANIFESTS[z].variants)


class _Engine589(Protocol):
    def __call__(self, inputs: BaselineResolvedInputs, *,
                 requests: tuple[BaselinePreviewRequest375,...]) -> BaselineEnginePreview375: ...


def _requests589(requests: tuple[BaselinePreviewRequest375,...]) -> dict[VariantKey589,BaselinePreviewRequest375]:
    if type(requests) is not tuple or len(requests)>len(keys589()):
        raise ValueError("MST_589_BOUNDED_VARIANT_REQUESTS")
    indexed: dict[VariantKey589,BaselinePreviewRequest375]={}
    for request in requests:
        if type(request) is not BaselinePreviewRequest375:
            raise ValueError("MST_589_EXACT_REQUEST")
        key=VariantKey589(request.zone_id,request.strategy,request.variant_id)
        if key in indexed:
            raise ValueError("MST_589_DUPLICATE_VARIANT")
        indexed[key]=request
    return indexed


def _lanes589(indexed: dict[VariantKey589,BaselinePreviewRequest375]) -> tuple[tuple[BaselinePreviewRequest375,...],...]:
    grouped: dict[tuple[str,Strategy],list[BaselinePreviewRequest375]]={}
    for key in keys589():
        if key in indexed:
            grouped.setdefault((key.zone_id,key.strategy),[]).append(indexed[key])
    n=max((len(v) for v in grouped.values()),default=0)
    return tuple(tuple(v[i] for v in grouped.values() if i<len(v)) for i in range(n))


def _lane589(inputs: BaselineResolvedInputs, lane: tuple[BaselinePreviewRequest375,...]) -> tuple[VariantRow589,...]:
    engine=cast(_Engine589,evaluate_baseline_preview)
    # Reject malformed scope using the existing engine contract, never select a fallback.
    result=engine(inputs,requests=lane)
    expected=tuple((z,s) for s in Strategy for z in ZONE_IDS)
    actual=tuple((r.decision.zone_id,r.decision.strategy) for r in result.rows)
    if result.as_of_utc!=inputs.as_of_utc or actual!=expected or result.decision!="NO_TRADE":
        raise ValueError("MST_589_ENGINE_SCOPE_DRIFT")
    by_scope=dict(zip(actual,result.rows))
    out=[]
    for request in lane:
        row=by_scope[(request.zone_id,request.strategy)]
        key=VariantKey589(request.zone_id,request.strategy,request.variant_id)
        if row.decision.status is not DecisionStatus.UNVERIFIED:
            raise ValueError("MST_589_ENGINE_AUTHORITY_DRIFT")
        if row.private_preview is None:
            out.append(VariantRow589(key,row,"CONFIG_REJECTED",request))
        elif row.variant_id!=request.variant_id:
            raise ValueError("MST_589_VARIANT_DRIFT")
        else:
            out.append(VariantRow589(key,row,"EVALUATED_UNVERIFIED",request,inputs,
                                     target599(key.zone_id,request.plan),request))
    return tuple(out)


def evaluate_variants589(inputs: BaselineResolvedInputs, *,
                         requests: tuple[BaselinePreviewRequest375,...]) -> VariantInventory589:
    if type(inputs) is not BaselineResolvedInputs:
        raise ValueError("MST_589_EXACT_INPUT")
    indexed=_requests589(requests)
    results={row.key:row for lane in _lanes589(indexed) for row in _lane589(inputs,lane)}
    return VariantInventory589(inputs.as_of_utc,tuple(results.get(k,VariantRow589(k,None,"NOT_REQUESTED"))
                                                      for k in keys589()))

@dataclass(frozen=True)
class VariantEvidence590:
    private_variant: VariantRow589
    completed_phases: tuple[str,...]
    rf_frame: Timeframe | None
    reason: str

    @property
    def complete(self) -> bool:
        return self.completed_phases==PHASES


def _assessments590(row: VariantRow589) -> tuple[tuple[RoutedPhaseInputs,object],...]:
    v=row.private_row
    if v is None or v.private_preview is None:
        return ()
    a=getattr(v.private_preview,"assessments",None)
    if type(a) is not tuple:
        return ()
    if any(type(pair) is not tuple or len(pair)!=2 or type(pair[0]) is not RoutedPhaseInputs for pair in a):
        raise ValueError("MST_590_EXACT_PHASE_EVIDENCE")
    return cast(tuple[tuple[RoutedPhaseInputs,object],...],a)


def _route590(route: RoutedPhaseInputs, key: VariantKey589) -> bool:
    variant_match = route.variant_id==key.variant_id or (
        key.zone_id=="S3" and key.variant_id=="S3/F_MICRO_BREAK"
        and route.phase=="R_E" and route.variant_id=="S3/E_MICRO_CHOCH")
    return (route.zone_id==key.zone_id and route.strategy is key.strategy
            and variant_match and route.phase in PHASES
            and route.predicate_ref==MANIFESTS[key.zone_id].predicate_for(route.phase))


def _complete590(route: RoutedPhaseInputs, proof: object) -> bool:
    state=getattr(getattr(proof,"state",None),"value",None)
    allowed=("GEOMETRY_MATCH_UNVERIFIED","CAUSAL_DISTANCE_UNCALIBRATED") if route.phase=="R_C" else ("GEOMETRY_MATCH_UNVERIFIED",)
    if route.zone_id=="B6" and route.phase=="R_E" and type(proof) is B6StrictIngredient569:
        allowed=("CAUSAL_DISTANCE_UNCALIBRATED",)
    return (getattr(proof,"candidate_evidence_complete",None) is True
            and state in allowed and not getattr(proof,"mandatory_gaps",()))


def _frame590(route: RoutedPhaseInputs) -> Timeframe | None:
    if route.selected_frame is not None:
        return route.selected_frame
    return route.fixed_frames[0] if not route.choice_frames and len(route.fixed_frames)==1 else None


def _trigger_frame593(row: VariantRow589, route: RoutedPhaseInputs) -> Timeframe | None:
    """Use the exact evaluated price-confirmation frame, not a support/volume frame."""
    rf = _frame590(route)
    if row.key.zone_id in TARGETS599 and row.key.zone_id not in ("B4","B5"):
        req = row.private_request
        if req is None or (req.zone_id,req.strategy,req.variant_id)!=(row.key.zone_id,row.key.strategy,row.key.variant_id):
            return None
        ref = target599(row.key.zone_id,req.plan)
        return frame599(route,ref) if ref is not None and ref==row.private_target599 else None
    if row.key.zone_id not in ("B4", "B5"):
        return rf
    req = row.private_request
    if req is None or (req.zone_id, req.strategy, req.variant_id) != (
            row.key.zone_id, row.key.strategy, row.key.variant_id):
        return None
    plan = req.plan
    if row.key.zone_id == "B4" and type(plan) is B4StrictPlan548:
        # B4 has no source-locked RF route frame; the strict plan carries it.
        ref=target599(row.key.zone_id,plan)
        return ref.frame if ref is not None and ref==row.private_target599 else None
    if row.key.zone_id == "B5" and type(plan) is B5StrictPlan561:
        # The route selects the support frame, not the distinct micro breakout.
        confirm = plan.scenario.prior.prior.prior.prior.prior.prior.prior
        ref=target599(row.key.zone_id,plan)
        return ref.frame if ref is not None and ref==row.private_target599 and rf is confirm.prior.timeframe else None
    return None


def evidence590(row: VariantRow589) -> VariantEvidence590:
    a=_assessments590(row)
    if not a:
        return VariantEvidence590(row,(),None,row.reason if row.reason!="EVALUATED_UNVERIFIED" else "NO_PHASE_EVIDENCE")
    phases=tuple(r.phase for r,_ in a)
    if phases!=tuple(p for p in PHASES if p in phases) or not all(_route590(r,row.key) for r,_ in a):
        raise ValueError("MST_590_PHASE_SCOPE_OR_ORDER")
    by_phase={r.phase:(r,p) for r,p in a}
    done=[]
    for phase in PHASES:
        item=by_phase.get(phase)
        if item is None or not _complete590(*item):
            break
        done.append(phase)
    rf=_trigger_frame593(row,by_phase["R_F"][0]) if tuple(done)==PHASES else None
    return VariantEvidence590(row,tuple(done),rf,"STRICT_CANDIDATE_ONLY" if tuple(done)==PHASES else "INCOMPLETE_UNVERIFIED")


def inventory_evidence590(inventory: VariantInventory589) -> tuple[VariantEvidence590,...]:
    if type(inventory) is not VariantInventory589 or tuple(r.key for r in inventory.rows)!=keys589():
        raise ValueError("MST_590_COMPLETE_MANIFEST_INVENTORY")
    return tuple(evidence590(r) for r in inventory.rows)
