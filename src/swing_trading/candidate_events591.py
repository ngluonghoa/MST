"""§591 exact historical origin witness from same-snapshot strict candidates."""
from dataclasses import dataclass
from datetime import datetime
from typing import AbstractSet, cast

from .b2_confirm519 import B2ConfirmPlan519
from .b4_confirm541 import B4ConfirmPlan541
from .b5_confirm553 import B5ConfirmPlan553
from .b8_causal_execution579 import B8BoundPlan579
from .s4_rejection467 import S4ConfirmPlan470
from .s6_breakout479 import S6ConfirmPlan482
from .b2_context516 import eligible516, rows516
from .b4_transition538 import B4TransitionIngredient538
from .b5_breakout549 import B5BreakoutIngredient549
from .candidate_rf599 import TARGETS599, target599, resolve599
from .candidate_inventory589 import VariantEvidence590, VariantKey589, _assessments590, _frame590, _route590, _complete590
from .contracts import Strategy
from .market_data import Timeframe
from .private_multitf_readiness import BaselineResolvedInputs
from .s6_breakout479 import S6Ingredient479
from .s5_holdings477 import S5StrictPlan478, S5StrictIngredient478
from .s5_transition473 import S5Ingredient473, S5TransitionPlan473
from .s7_holdings490 import S7StrictPlan491, S7StrictIngredient491
from .s7_breakdown486 import S7Ingredient486, S7BreakdownPlan486
from .b4_strict548 import B4StrictPlan548, B4StrictIngredient548
from .b4_transition538 import B4TransitionPlan538
from .b5_strict561 import B5StrictPlan561, B5StrictIngredient561
from .s6_breakout479 import S6BreakoutPlan479
from .s6_holdings484 import S6StrictPlan485, S6StrictIngredient485
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class OriginWitness591:
    key: VariantKey589
    event_id: str
    private_bar: CanonicalCandleV12
    kind: str


def _origin_fields591(proof: object) -> tuple[str|None,datetime|None,datetime|None,str|None,str] | None:
    p=getattr(proof,"private_ingredient",None)
    if type(p) is B4TransitionIngredient538:
        return p.private_event_id,p.private_event_start,p.private_event_known,p.private_event_revision,"BULLISH_TRANSITION"
    if type(p) is B5BreakoutIngredient549:
        p=p.private_origin
    if type(p) is S6Ingredient479:
        return p.private_event_id,p.private_event_start,p.private_event_known,None,"BULLISH_BREAKOUT"
    return None


def _resolve591(inputs: BaselineResolvedInputs, event: str, start: datetime,
                known: datetime, revision: str|None, frame: Timeframe|None) -> CanonicalCandleV12|None:
    frames=(frame,) if frame is not None else (Timeframe.D1,Timeframe.H1)
    matches=[]
    for tf in frames:
        for row in rows516(inputs,tf):
            if row.market_bar_key.bar_start_utc!=start:
                continue
            b=eligible516(row,inputs.as_of_utc)
            if b is None or b.verified_at_utc!=known or b.source_event_ids.count(event)!=1:
                continue
            if revision is not None and b.observation_revision.source_revision_or_payload_digest!=revision:
                continue
            matches.append(b)
    return matches[0] if len(matches)==1 else None


def _prior_bar609(inputs: BaselineResolvedInputs, frame: Timeframe, index: int,
                  event: str, start: datetime, known: datetime,
                  revision: str) -> CanonicalCandleV12|None:
    rows=rows516(inputs,frame)
    if type(index) is not int or not 0<=index<len(rows):
        return None
    b=eligible516(rows[index],inputs.as_of_utc)
    if (b is None or b.verified_at_utc is None
            or b.market_bar_key.bar_start_utc!=start
            or not b.verified_at_utc<=known<=inputs.as_of_utc
            or b.source_event_ids.count(event)!=1
            or b.observation_revision.source_revision_or_payload_digest!=revision):
        return None
    return b


def _bearish_transition609(inputs: BaselineResolvedInputs, evidence: VariantEvidence590) -> OriginWitness591|None:
    row=evidence.private_variant
    req=row.private_request
    if (row.private_inputs599!=inputs or req is None
            or (req.zone_id,req.strategy,req.variant_id)!=(row.key.zone_id,row.key.strategy,row.key.variant_id)
            or type(req.plan) is not S5StrictPlan478 or "R0" not in evidence.completed_phases):
        return None
    a=_assessments590(row)
    if not a:
        return None
    route,proof=a[0]
    if (route.phase!="R0" or not _route590(route,row.key) or not _complete590(route,proof)
            or type(proof) is not S5StrictIngredient478):
        return None
    ingredient=proof.private_ingredient
    p=req.plan.scenario.geometry.early.rally.context
    if (type(p) is not S5TransitionPlan473 or type(ingredient) is not S5Ingredient473
            or ingredient.private_event_id!=p.event_id or ingredient.private_event_start!=p.bar_start_utc):
        return None
    b=_prior_bar609(inputs,p.timeframe,p.target_index,p.event_id,p.bar_start_utc,
                    p.event_known_at_utc,p.revision_digest)
    return OriginWitness591(row.key,p.event_id,b,"BEARISH_TRANSITION") if b is not None else None


def _bearish_breakdown610(inputs: BaselineResolvedInputs, evidence: VariantEvidence590) -> OriginWitness591|None:
    row=evidence.private_variant
    req=row.private_request
    if (row.private_inputs599!=inputs or req is None
            or (req.zone_id,req.strategy,req.variant_id)!=(row.key.zone_id,row.key.strategy,row.key.variant_id)
            or type(req.plan) is not S7StrictPlan491 or "R0" not in evidence.completed_phases):
        return None
    a=_assessments590(row)
    if not a:
        return None
    route,proof=a[0]
    if (route.phase!="R0" or not _route590(route,row.key) or not _complete590(route,proof)
            or type(proof) is not S7StrictIngredient491):
        return None
    ingredient=proof.private_ingredient
    p=req.plan.scenario.geometry.early.retest.breakdown
    if (type(p) is not S7BreakdownPlan486 or type(ingredient) is not S7Ingredient486
            or ingredient.private_event_id!=p.event_id or ingredient.private_event_start!=p.bar_start_utc
            or ingredient.private_event_known!=p.event_known_at_utc):
        return None
    b=_prior_bar609(inputs,p.timeframe,p.target_index,p.event_id,p.bar_start_utc,
                    p.event_known_at_utc,p.revision_digest)
    return OriginWitness591(row.key,p.event_id,b,"BEARISH_BREAKDOWN") if b is not None else None


def _origin619(inputs: BaselineResolvedInputs, evidence: VariantEvidence590) -> OriginWitness591|None:
    row=evidence.private_variant
    req=row.private_request
    if (row.private_inputs599!=inputs or req is None or "R0" not in evidence.completed_phases
            or (req.zone_id,req.strategy,req.variant_id)!=(row.key.zone_id,row.key.strategy,row.key.variant_id)
            or type(req.plan) is not B4StrictPlan548):
        return None
    a=_assessments590(row)
    if not a:
        return None
    route,proof=a[0]
    if (route.phase!="R0" or not _route590(route,row.key) or not _complete590(route,proof)
            or type(proof) is not B4StrictIngredient548):
        return None
    p=req.plan.scenario.prior.prior.prior.prior.prior.prior.prior.prior.context
    if type(p) is not B4TransitionPlan538 or _origin_fields591(proof)!=(p.event_id,p.bar_start_utc,p.event_known_at_utc,p.revision_digest,"BULLISH_TRANSITION"):
        return None
    b=_prior_bar609(inputs,p.timeframe,p.target_index,p.event_id,p.bar_start_utc,
                    p.event_known_at_utc,p.revision_digest)
    return OriginWitness591(row.key,p.event_id,b,"BULLISH_TRANSITION") if b is not None else None


def _origin620(inputs: BaselineResolvedInputs, evidence: VariantEvidence590) -> OriginWitness591|None:
    row=evidence.private_variant
    req=row.private_request
    if (row.private_inputs599!=inputs or req is None or "R0" not in evidence.completed_phases
            or (req.zone_id,req.strategy,req.variant_id)!=(row.key.zone_id,row.key.strategy,row.key.variant_id)
            or type(req.plan) is not B5StrictPlan561):
        return None
    a=_assessments590(row)
    if not a:
        return None
    route,proof=a[0]
    if (route.phase!="R0" or not _route590(route,row.key) or not _complete590(route,proof)
            or type(proof) is not B5StrictIngredient561):
        return None
    p=req.plan.scenario.prior.prior.prior.prior.prior.prior.prior.prior.prior.prior.prior.origin
    if type(p) is not S6BreakoutPlan479 or _origin_fields591(proof)!=(p.event_id,p.bar_start_utc,p.event_known_at_utc,None,"BULLISH_BREAKOUT"):
        return None
    b=_prior_bar609(inputs,p.timeframe,p.target_index,p.event_id,p.bar_start_utc,
                    p.event_known_at_utc,p.revision_digest)
    return OriginWitness591(row.key,p.event_id,b,"BULLISH_BREAKOUT") if b is not None else None


def _origin621(inputs: BaselineResolvedInputs, evidence: VariantEvidence590) -> OriginWitness591|None:
    row=evidence.private_variant
    req=row.private_request
    if (row.private_inputs599!=inputs or req is None or "R0" not in evidence.completed_phases
            or (req.zone_id,req.strategy,req.variant_id)!=(row.key.zone_id,row.key.strategy,row.key.variant_id)
            or type(req.plan) is not S6StrictPlan485):
        return None
    a=_assessments590(row)
    if not a:
        return None
    route,proof=a[0]
    if (route.phase!="R0" or not _route590(route,row.key) or not _complete590(route,proof)
            or type(proof) is not S6StrictIngredient485):
        return None
    p=req.plan.scenario.geometry.geometry.early.failure.breakout
    if type(p) is not S6BreakoutPlan479 or _origin_fields591(proof)!=(p.event_id,p.bar_start_utc,p.event_known_at_utc,None,"BULLISH_BREAKOUT"):
        return None
    b=_prior_bar609(inputs,p.timeframe,p.target_index,p.event_id,p.bar_start_utc,
                    p.event_known_at_utc,p.revision_digest)
    return OriginWitness591(row.key,p.event_id,b,"BULLISH_BREAKOUT") if b is not None else None


def inspect_origin591(inputs: BaselineResolvedInputs, evidence: VariantEvidence590) -> OriginWitness591|None:
    row=evidence.private_variant
    if row.key.zone_id=="B4":
        return _origin619(inputs,evidence)
    if row.key.zone_id=="B5":
        return _origin620(inputs,evidence)
    if row.key.zone_id=="S6":
        return _origin621(inputs,evidence)
    if row.key.zone_id=="S5":
        return _bearish_transition609(inputs,evidence)
    if row.key.zone_id=="S7":
        return _bearish_breakdown610(inputs,evidence)
    if row.key.zone_id not in ("B4","B5","S6") or "R0" not in evidence.completed_phases:
        return None
    a=_assessments590(row)
    if not a or a[0][0].phase!="R0":
        return None
    route,proof=a[0]
    fields=_origin_fields591(proof)
    if fields is None:
        return None
    event,start,known,revision,kind=fields
    if event is None or start is None or known is None:
        return None
    b=_resolve591(inputs,event,start,known,revision,_frame590(route))
    return OriginWitness591(row.key,event,b,kind) if b is not None else None


@dataclass(frozen=True)
class TradeIdea592:
    members: tuple[VariantKey589,...]
    private_origin: OriginWitness591|None

    @property
    def strategy(self) -> Strategy:
        return self.members[0].strategy


def _group592(evidence: tuple[VariantEvidence590,...], origins: tuple[OriginWitness591,...]) -> tuple[TradeIdea592,...]:
    by_key={w.key:w for w in origins}
    complete=tuple(e.private_variant.key for e in evidence if e.complete)
    if len(set(complete))!=len(complete) or len(by_key)!=len(origins) or not set(by_key)<=set(complete):
        raise ValueError("MST_592_DUPLICATE_OR_ORPHAN_ORIGIN")
    groups: dict[tuple[object,...],list[VariantKey589]]={}
    for key in complete:
        w=by_key.get(key)
        if w is None:
            identity: tuple[object,...]=("UNBOUND",key)
        else:
            identity=(key.strategy,key.zone_id[0],w.event_id,w.private_bar.market_bar_key,
                      w.private_bar.observation_revision)
        groups.setdefault(identity,[]).append(key)
    return tuple(TradeIdea592(tuple(members),by_key.get(members[0])) for members in groups.values())


def group_origins592(inputs: BaselineResolvedInputs, evidence: tuple[VariantEvidence590,...]) -> tuple[TradeIdea592,...]:
    witnesses=[]
    for e in evidence:
        if e.complete:
            w=inspect_origin591(inputs,e)
            if w is not None:
                witnesses.append(w)
    return _group592(evidence,tuple(witnesses))


@dataclass(frozen=True)
class TriggerWitness593:
    key: VariantKey589
    event_id: str
    private_bar: CanonicalCandleV12
    private_confirmation_bar: CanonicalCandleV12|None = None


def _trigger_plan593(plan: object) -> tuple[Timeframe,int,str|None,str|None,datetime|None]|None:
    value=plan
    for _ in range(16):
        if type(value) in (B2ConfirmPlan519,B4ConfirmPlan541,B5ConfirmPlan553):
            p=cast(B2ConfirmPlan519|B4ConfirmPlan541|B5ConfirmPlan553,value)
            return p.timeframe,p.target_index,p.event_id,p.event_revision,p.event_known_at_utc
        if type(value) is B8BoundPlan579:
            rf=value.prior.rf
            return None if rf is None else (rf.timeframe,rf.breakout_index,value.rf_event_id,value.rf_revision,value.rf_known_at_utc)
        if type(value) in (S4ConfirmPlan470,S6ConfirmPlan482):
            q=cast(S4ConfirmPlan470|S6ConfirmPlan482,value)
            return q.timeframe,q.target_index,None,None,None
        next_value=getattr(value,"scenario",None)
        if next_value is None:
            next_value=getattr(value,"prior",None)
        if next_value is None:
            next_value=getattr(value,"geometry",None)
        if next_value is None:
            return None
        value=next_value
    return None


def _extended_trigger599(inputs: BaselineResolvedInputs,e: VariantEvidence590) -> TriggerWitness593|None:
    row=e.private_variant
    req=row.private_request
    if req is None or row.private_inputs599!=inputs:
        return None
    ref=target599(row.key.zone_id,req.plan)
    if ref is None or ref!=row.private_target599 or ref.frame is not e.rf_frame:
        return None
    resolved=resolve599(inputs,ref)
    if resolved is None:
        return None
    event,bar,weekly=resolved
    return TriggerWitness593(row.key,event,bar,weekly)


def inspect_trigger593(inputs: BaselineResolvedInputs,e: VariantEvidence590) -> TriggerWitness593|None:
    row=e.private_variant
    if not e.complete or row.private_request is None:
        return None
    req=row.private_request
    if (req.zone_id,req.strategy,req.variant_id)!=(row.key.zone_id,row.key.strategy,row.key.variant_id):
        return None
    if row.key.zone_id in TARGETS599:
        return _extended_trigger599(inputs,e)
    if row.key.zone_id not in ("B2","B4","B5","B8","S4","S6"):
        return None
    target=_trigger_plan593(req.plan)
    if target is None:
        return None
    frame,index,event,revision,known=target
    if e.rf_frame is not frame:
        return None
    rows=rows516(inputs,frame)
    if type(index) is not int or not 0<=index<len(rows):
        return None
    b=eligible516(rows[index],inputs.as_of_utc)
    if b is None or b.verified_at_utc is None:
        return None
    if event is None:
        if len(b.source_event_ids)!=1:
            return None
        event=b.source_event_ids[0]
    elif b.verified_at_utc!=known or b.observation_revision.source_revision_or_payload_digest!=revision:
        return None
    if b.source_event_ids.count(event)!=1:
        return None
    return TriggerWitness593(row.key,event,b)


@dataclass(frozen=True)
class CandidateSelection594:
    members: tuple[VariantKey589,...]
    primary: VariantKey589|None
    secondary: tuple[VariantKey589,...]
    reason: str


def _prior_specific617(origin: OriginWitness591, trigger: TriggerWitness593|None) -> bool:
    if trigger is None or origin.key!=trigger.key:
        return False
    bar=origin.private_bar
    target=trigger.private_bar
    return (bar.verified_at_utc is not None
            and bar.market_bar_key.instrument_id==target.market_bar_key.instrument_id
            and origin.event_id!=trigger.event_id
            and bar.verified_at_utc<=target.market_bar_key.bar_start_utc
            and bar.market_bar_key!=target.market_bar_key)


def _specific594(members: tuple[VariantKey589,...], origin_keys: set[VariantKey589], transition_keys: AbstractSet[VariantKey589]=frozenset(), breakdown_keys: AbstractSet[VariantKey589]=frozenset()) -> VariantKey589|None:
    if len(members)==1:
        return members[0]
    zones={k.zone_id for k in members}
    if len(members)!=2:
        return None
    if zones=={"B2","B5"}:
        return next((k for k in members if k.zone_id=="B5" and k in origin_keys),None)
    if zones=={"S4","S6"}:
        return next((k for k in members if k.zone_id=="S6" and k in origin_keys),None)
    if zones=={"S2","S5"}:
        return next((k for k in members if k.zone_id=="S5" and k in transition_keys),None)
    if zones=={"S2","S7"}:
        return next((k for k in members if k.zone_id=="S7" and k in breakdown_keys),None)
    return None


def _select594(evidence: tuple[VariantEvidence590,...], triggers: tuple[TriggerWitness593,...],
                origins: tuple[OriginWitness591,...]) -> tuple[CandidateSelection594,...]:
    by_key={w.key:w for w in triggers}
    complete=tuple(e.private_variant.key for e in evidence if e.complete)
    if len(set(complete))!=len(complete) or len(by_key)!=len(triggers) or not set(by_key)<=set(complete):
        raise ValueError("MST_594_EXACT_TRIGGER_INVENTORY")
    if len({w.key for w in origins})!=len(origins) or not {w.key for w in origins}<=set(complete):
        raise ValueError("MST_623_EXACT_ORIGIN_INVENTORY")
    origin_keys={w.key for w in origins if w.kind=="BULLISH_BREAKOUT" and _prior_specific617(w,by_key.get(w.key))}
    transition_keys={w.key for w in origins if w.kind=="BEARISH_TRANSITION" and _prior_specific617(w,by_key.get(w.key))}
    breakdown_keys={w.key for w in origins if w.kind=="BEARISH_BREAKDOWN" and _prior_specific617(w,by_key.get(w.key))}
    required_kind={"B4":"BULLISH_TRANSITION","B5":"BULLISH_BREAKOUT","S5":"BEARISH_TRANSITION",
                   "S6":"BULLISH_BREAKOUT","S7":"BEARISH_BREAKDOWN"}
    witnessed={w.key for w in origins if required_kind.get(w.key.zone_id)==w.kind
               and _prior_specific617(w,by_key.get(w.key))}
    groups: dict[tuple[object,...],list[VariantKey589]]={}
    for k in complete:
        w=by_key.get(k)
        identity: tuple[object,...]=("UNBOUND",k) if w is None else (
            k.strategy,k.zone_id[0],w.event_id,w.private_bar.market_bar_key,w.private_bar.observation_revision)
        groups.setdefault(identity,[]).append(k)
    out=[]
    for members in groups.values():
        m=tuple(members)
        primary=_specific594(m,origin_keys,transition_keys,breakdown_keys) if m[0] in by_key else None
        if primary is not None and primary.zone_id in required_kind and primary not in witnessed:
            primary=None
        reason="EXACT_TRIGGER_SPECIFICITY_CANDIDATE" if primary is not None else "PRIMARY_UNRESOLVED"
        out.append(CandidateSelection594(m,primary,tuple(k for k in m if k!=primary) if primary else (),reason))
    return tuple(out)


def select_candidates594(inputs: BaselineResolvedInputs,evidence: tuple[VariantEvidence590,...]) -> tuple[CandidateSelection594,...]:
    triggers=[]
    origins=[]
    for e in evidence:
        if e.complete:
            t=inspect_trigger593(inputs,e)
            o=inspect_origin591(inputs,e)
            if t is not None:
                triggers.append(t)
            if o is not None:
                origins.append(o)
    return _select594(evidence,tuple(triggers),tuple(origins))


@dataclass(frozen=True)
class CandidateConflict595:
    buy: VariantKey589
    sell: VariantKey589
    reason: str

    @property
    def decision(self) -> str:
        return "NO_TRADE"


def _conflict595(b: VariantEvidence590,s: VariantEvidence590,
                 by_key: dict[VariantKey589,TriggerWitness593]) -> str:
    if b.rf_frame is None or s.rf_frame is None:
        return "FRAME_UNRESOLVED_NO_TRADE"
    if b.rf_frame is not s.rf_frame:
        return "CROSS_FRAME_WATCH_BOTH_PRESERVED"
    x,y=by_key.get(b.private_variant.key),by_key.get(s.private_variant.key)
    if x is None or y is None:
        return "SAME_FRAME_TIMING_UNRESOLVED_NO_TRADE"
    if x.private_bar.market_bar_key==y.private_bar.market_bar_key:
        if x.private_bar.observation_revision!=y.private_bar.observation_revision:
            return "SAME_FRAME_REVISION_CONFLICT_NO_TRADE"
        return "SAME_FRAME_CONFLICT_NO_TRADE"
    return "DISTINCT_TRIGGER_TIMES_NO_TRADE"


def _conflicts595(evidence: tuple[VariantEvidence590,...],triggers: tuple[TriggerWitness593,...]) -> tuple[CandidateConflict595,...]:
    by_key={w.key:w for w in triggers}
    complete=tuple(e for e in evidence if e.complete)
    if len(by_key)!=len(triggers) or not set(by_key)<={e.private_variant.key for e in complete}:
        raise ValueError("MST_595_EXACT_TRIGGER_SCOPE")
    return tuple(CandidateConflict595(b.private_variant.key,s.private_variant.key,_conflict595(b,s,by_key))
                 for b in complete for s in complete
                 if b.private_variant.key.zone_id.startswith("B") and s.private_variant.key.zone_id.startswith("S")
                 and b.private_variant.key.strategy is s.private_variant.key.strategy)


def inspect_conflicts595(inputs: BaselineResolvedInputs,evidence: tuple[VariantEvidence590,...]) -> tuple[CandidateConflict595,...]:
    triggers=[]
    for e in evidence:
        w=inspect_trigger593(inputs,e)
        if w is not None:
            triggers.append(w)
    return _conflicts595(evidence,tuple(triggers))
