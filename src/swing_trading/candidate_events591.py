"""§591 exact historical origin witness from same-snapshot strict candidates."""
from dataclasses import dataclass
from datetime import datetime

from .b2_context516 import eligible516, rows516
from .b4_transition538 import B4TransitionIngredient538
from .b5_breakout549 import B5BreakoutIngredient549
from .candidate_inventory589 import VariantEvidence590, VariantKey589, _assessments590, _frame590
from .contracts import Strategy
from .market_data import Timeframe
from .private_multitf_readiness import BaselineResolvedInputs
from .s6_breakout479 import S6Ingredient479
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


def inspect_origin591(inputs: BaselineResolvedInputs, evidence: VariantEvidence590) -> OriginWitness591|None:
    row=evidence.private_variant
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
