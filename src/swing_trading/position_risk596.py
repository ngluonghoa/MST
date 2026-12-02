"""§596 epistemic position candidate boundary; never account verification."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal, localcontext
from typing import Protocol, cast
from enum import Enum

from .b2_context516 import eligible516, rows516
from .market_data import Timeframe, PriceBasis
from .source_quality import CanonicalCandleV12
from .b8_portfolio429 import B8PortfolioPlan429, B8PortfolioResult429
from .candidate_inventory589 import VariantKey589, VariantEvidence590, VariantInventory589, evaluate_variants589, inventory_evidence590, _assessments590
from .candidate_events591 import TradeIdea592, CandidateSelection594, CandidateConflict595, group_origins592, select_candidates594, inspect_conflicts595
from .engine import BaselinePreviewRequest375, D1ContextPlan383
from .unified_mode459 import EngineMode, CandidateProfile459, configuration_digest
from .contracts import Strategy
from .private_multitf_readiness import BaselineResolvedInputs


class PositionState596(str,Enum):
    NOT_PROVIDED="NOT_PROVIDED"
    FLAT_CANDIDATE="FLAT_CANDIDATE"
    OPEN_CANDIDATE="OPEN_CANDIDATE"
    STALE="STALE"
    CONFLICTING="CONFLICTING"
    UNVERIFIED="UNVERIFIED"


@dataclass(frozen=True)
class PositionSnapshot596:
    instrument_id: str
    exchange: str
    strategy: Strategy
    source_id: str
    revision: str
    known_at_utc: datetime
    shares: int
    settled_shares: int
    protective_stop: Decimal|None
    stop_known_at_utc: datetime|None


@dataclass(frozen=True)
class PositionEvidence596:
    state: PositionState596
    reason: str
    private_snapshot: PositionSnapshot596|None = None

    @property
    def position_verified(self) -> bool:
        return False

    @property
    def sell_quantity(self) -> None:
        return None


def _utc596(t: object) -> bool:
    return type(t) is datetime and t.utcoffset()==timedelta(0)


def _decimal596(v: object) -> bool:
    return type(v) is Decimal and v.is_finite() and v>0


def _validate596(p: PositionSnapshot596) -> None:
    if type(p) is not PositionSnapshot596 or type(p.strategy) is not Strategy:
        raise ValueError("MST_596_EXACT_POSITION_SNAPSHOT")
    if any(type(v) is not str or not v.strip() for v in (p.instrument_id,p.exchange,p.source_id,p.revision)):
        raise ValueError("MST_596_EXPLICIT_POSITION_SCOPE")
    if not _utc596(p.known_at_utc):
        raise ValueError("MST_596_EXACT_POSITION_CLOCK")
    if type(p.shares) is not int or type(p.settled_shares) is not int or not 0<=p.settled_shares<=p.shares:
        raise ValueError("MST_596_NONNEGATIVE_POSITION_COUNTS")
    if (p.protective_stop is None)!=(p.stop_known_at_utc is None):
        raise ValueError("MST_596_COMPLETE_STOP_POLICY")
    if p.protective_stop is not None and (not _decimal596(p.protective_stop) or not _utc596(p.stop_known_at_utc)):
        raise ValueError("MST_596_EXPLICIT_STOP_PRICE_AND_CLOCK")


def resolve_position596(inputs: BaselineResolvedInputs, *,strategy: Strategy,
                        snapshots: tuple[PositionSnapshot596,...],max_age_seconds: int) -> PositionEvidence596:
    if type(inputs) is not BaselineResolvedInputs or type(strategy) is not Strategy:
        raise ValueError("MST_596_EXACT_INPUT_SCOPE")
    if type(snapshots) is not tuple or len(snapshots)>16 or type(max_age_seconds) is not int or not 0<=max_age_seconds<=86400:
        raise ValueError("MST_596_EXPLICIT_BOUNDED_POLICY")
    if not snapshots:
        return PositionEvidence596(PositionState596.NOT_PROVIDED,"NO_POSITION_DATA_PROVIDED")
    for p in snapshots:
        _validate596(p)
    if any((p.instrument_id,p.exchange,p.strategy)!=(inputs.instrument_id,inputs.exchange,strategy) for p in snapshots):
        return PositionEvidence596(PositionState596.CONFLICTING,"POSITION_SCOPE_MISMATCH")
    if len(set(snapshots))!=1:
        return PositionEvidence596(PositionState596.CONFLICTING,"POSITION_REVISION_OR_SOURCE_CONFLICT")
    p=snapshots[0]
    age=inputs.as_of_utc-p.known_at_utc
    if age<timedelta(0) or (p.stop_known_at_utc is not None and p.stop_known_at_utc>inputs.as_of_utc):
        return PositionEvidence596(PositionState596.UNVERIFIED,"POSITION_OR_STOP_NOT_YET_KNOWN")
    if age>timedelta(seconds=max_age_seconds):
        return PositionEvidence596(PositionState596.STALE,"EXPLICIT_POSITION_FRESHNESS_EXCEEDED")
    state=PositionState596.OPEN_CANDIDATE if p.shares else PositionState596.FLAT_CANDIDATE
    return PositionEvidence596(state,"HYPOTHETICAL_POSITION_ONLY",p)


@dataclass(frozen=True)
class ProtectiveExit597:
    state: str
    reason: str
    private_position: PositionEvidence596
    private_bar: CanonicalCandleV12|None = None

    @property
    def sell_quantity(self) -> None:
        return None

    @property
    def action_eligible(self) -> bool:
        return False


def inspect_protective_exit597(inputs: BaselineResolvedInputs, *,strategy: Strategy,
                              snapshots: tuple[PositionSnapshot596,...],max_age_seconds: int,
                              timeframe: Timeframe) -> ProtectiveExit597:
    if type(timeframe) is not Timeframe or timeframe not in (Timeframe.M15,Timeframe.H1,Timeframe.D1):
        raise ValueError("MST_597_EXPLICIT_CLOSED_FRAME")
    p=resolve_position596(inputs,strategy=strategy,snapshots=snapshots,max_age_seconds=max_age_seconds)
    q=p.private_snapshot
    if p.state is not PositionState596.OPEN_CANDIDATE or q is None:
        return ProtectiveExit597("BLOCKED","OPEN_POSITION_CANDIDATE_REQUIRED",p)
    if q.protective_stop is None or q.stop_known_at_utc is None:
        return ProtectiveExit597("MISSING_INPUT","EXPLICIT_PROTECTIVE_STOP_REQUIRED",p)
    rows=rows516(inputs,timeframe)
    if not rows:
        return ProtectiveExit597("MISSING_INPUT","LATEST_RAW_BAR_MISSING",p)
    b=eligible516(rows[-1],inputs.as_of_utc)
    if b is None or b.market_bar_key.price_basis is not PriceBasis.RAW:
        return ProtectiveExit597("BLOCKED","LATEST_RAW_BAR_NOT_CAUSAL",p)
    if max(q.known_at_utc,q.stop_known_at_utc)>b.market_bar_key.bar_start_utc:
        return ProtectiveExit597("BLOCKED","POSITION_OR_STOP_KNOWN_AFTER_BAR_START",p,b)
    if b.close>q.protective_stop:
        return ProtectiveExit597("NONMATCH","CLOSED_PRICE_ABOVE_STOP",p,b)
    if q.settled_shares<=0:
        return ProtectiveExit597("BLOCKED","STOP_BREACH_WITHOUT_SETTLED_SHARES",p,b)
    return ProtectiveExit597("PROTECTIVE_EXIT_CANDIDATE","CLOSED_STOP_BREACH_NO_ORDER_AUTHORITY",p,b)


@dataclass(frozen=True)
class AggregateBudget598:
    strategy: Strategy
    currency_policy: str
    price_unit_multiplier: Decimal
    equity: Decimal
    available_cash: Decimal
    reserved_risk: Decimal
    candidate_total_risk_fraction: Decimal
    known_at_utc: datetime
    max_age_seconds: int


@dataclass(frozen=True)
class AggregateRisk598:
    state: str
    reason: str
    private_cash: Decimal|None = None
    private_total_risk: Decimal|None = None

    @property
    def action_eligible(self) -> bool:
        return False


def _validate598(p: AggregateBudget598) -> None:
    if type(p) is not AggregateBudget598 or type(p.strategy) is not Strategy:
        raise ValueError("MST_598_EXACT_BUDGET")
    if type(p.currency_policy) is not str or not p.currency_policy.strip() or not _utc596(p.known_at_utc):
        raise ValueError("MST_598_EXPLICIT_UNITS_CLOCK")
    if type(p.max_age_seconds) is not int or not 0<=p.max_age_seconds<=86400:
        raise ValueError("MST_598_EXPLICIT_FRESHNESS")
    if not all(type(x) is Decimal and x.is_finite() and x>=0 for x in (
        p.price_unit_multiplier,p.equity,p.available_cash,p.reserved_risk,p.candidate_total_risk_fraction)):
        raise ValueError("MST_598_FINITE_BUDGET")
    if p.price_unit_multiplier<=0 or p.equity<=0 or not 0<p.candidate_total_risk_fraction<=1:
        raise ValueError("MST_598_POSITIVE_BUDGET_AND_CAP")


def _components598(ideas: tuple[TradeIdea592,...], selections: tuple[CandidateSelection594,...],
                   strategy: Strategy) -> tuple[frozenset[VariantKey589],...]:
    groups=[set(i.members) for i in ideas if i.strategy is strategy and i.members[0].zone_id.startswith("B")]
    universe=set().union(*groups)
    for selection in selections:
        members=set(selection.members)
        if not members or not members<=universe:
            continue
        overlap=[g for g in groups if g&members]
        if len(overlap)>1:
            groups=[g for g in groups if g not in overlap]
            groups.append(set().union(*overlap))
    return tuple(frozenset(g) for g in groups)


def _portfolio_proof598(e: VariantEvidence590) -> B8PortfolioResult429|None:
    a=_assessments590(e.private_variant)
    if not e.complete or not a or a[-1][0].phase!="R_F":
        return None
    value=a[-1][1]
    for _ in range(16):
        p=getattr(value,"private_portfolio",None)
        if type(p) is B8PortfolioResult429:
            return p
        value=getattr(value,"private_ingredient",None) or getattr(value,"private_prior",None)
        if value is None:
            break
    return None


def _portfolio_terms598(e: VariantEvidence590) -> B8PortfolioPlan429|None:
    row=e.private_variant
    req=row.private_request
    if (req is None or req!=row.private_request627
            or (req.zone_id,req.strategy,req.variant_id)!=(row.key.zone_id,row.key.strategy,row.key.variant_id)):
        return None
    value: object=req.plan
    for _ in range(16):
        p=getattr(value,"portfolio",None)
        if type(p) is B8PortfolioPlan429:
            return p
        value=getattr(value,"scenario",None) or getattr(value,"prior",None)
        if value is None:
            break
    return None


def _exposure598(e: VariantEvidence590,p: AggregateBudget598) -> tuple[Decimal,Decimal]|None:
    proof,terms=_portfolio_proof598(e),_portfolio_terms598(e)
    if proof is None or terms is None or proof.candidate_match is not True:
        return None
    if (terms.strategy is not p.strategy or terms.currency_policy!=p.currency_policy
            or terms.price_unit_multiplier!=p.price_unit_multiplier):
        return None
    cash,risk=proof.cash_required,proof.added_risk
    if cash is None or risk is None or not _decimal596(cash) or not _decimal596(risk):
        return None
    with localcontext() as ctx:
        ctx.prec=50
        total=terms.reserved_risk+risk
        if (proof.state!="COMPUTED_UNCALIBRATED" or proof.total_risk!=total
                or cash>terms.available_cash or risk>terms.equity*terms.candidate_trade_risk_fraction
                or total>terms.equity*terms.candidate_total_risk_fraction):
            return None
    return cash,risk


def aggregate_risk598(inputs: BaselineResolvedInputs,evidence: tuple[VariantEvidence590,...], *,
                      budget: AggregateBudget598, representatives: tuple[VariantKey589,...]) -> AggregateRisk598:
    _validate598(budget)
    if type(representatives) is not tuple or any(type(k) is not VariantKey589 for k in representatives):
        raise ValueError("MST_598_EXACT_REPRESENTATIVES")
    age=inputs.as_of_utc-budget.known_at_utc
    if age<timedelta(0) or age>timedelta(seconds=budget.max_age_seconds):
        return AggregateRisk598("BLOCKED","BUDGET_CLOCK_OR_FRESHNESS")
    if any(e.complete and e.private_variant.key.strategy is budget.strategy
           and e.private_variant.key.zone_id.startswith("B")
           and e.private_variant.private_inputs599!=inputs for e in evidence):
        return AggregateRisk598("BLOCKED","AGGREGATE_EVIDENCE_SNAPSHOT_MISMATCH")
    ideas=group_origins592(inputs,evidence)
    selections=select_candidates594(inputs,evidence)
    groups=_components598(ideas,selections,budget.strategy)
    if not groups:
        return AggregateRisk598("MISSING_INPUT","NO_COMPLETE_BUY_IDEAS")
    chosen=set(representatives)
    if len(chosen)!=len(representatives) or not chosen<=set().union(*groups) or any(len(chosen&g)!=1 for g in groups):
        return AggregateRisk598("BLOCKED","ONE_EXPLICIT_REPRESENTATIVE_PER_OVERLAPPING_IDEA")
    indexed={e.private_variant.key:e for e in evidence}
    exposures=[_exposure598(indexed[k],budget) for k in representatives]
    if any(x is None for x in exposures):
        return AggregateRisk598("MISSING_INPUT","EXACT_MATCHED_SAME_UNIT_PORTFOLIO_EVIDENCE_REQUIRED")
    with localcontext() as ctx:
        ctx.prec=50
        values=[x for x in exposures if x is not None]
        cash=sum((x[0] for x in values),Decimal(0))
        risk=budget.reserved_risk+sum((x[1] for x in values),Decimal(0))
        match=cash<=budget.available_cash and risk<=budget.equity*budget.candidate_total_risk_fraction
    return AggregateRisk598("MATCH_CANDIDATE" if match else "NONMATCH","HYPOTHETICAL_AGGREGATE_BUDGET_ONLY",cash,risk)


@dataclass(frozen=True)
class CrossZonePreview598:
    mode: EngineMode
    private_inventory: VariantInventory589
    private_evidence: tuple[VariantEvidence590,...]
    private_ideas: tuple[TradeIdea592,...]
    private_selections: tuple[CandidateSelection594,...]
    private_conflicts: tuple[CandidateConflict595,...]

    @property
    def decision(self) -> str:
        return "NO_TRADE"

    @property
    def action_eligible(self) -> bool:
        return False


class _Digest598(Protocol):
    def __call__(self,requests: tuple[BaselinePreviewRequest375,...], *,
                 trend_plan: D1ContextPlan383|None) -> str: ...


def evaluate_cross_zone598(inputs: BaselineResolvedInputs, *, mode: EngineMode,
                           profile: CandidateProfile459) -> CrossZonePreview598:
    if type(mode) is not EngineMode or type(profile) is not CandidateProfile459:
        raise ValueError("MST_598_EXACT_PROFILE_MODE")
    if mode is EngineMode.PRODUCTION:
        raise ValueError("MST_598_PRODUCTION_NOT_QUALIFIED")
    if profile.trend_plan is not None:
        raise ValueError("MST_598_EXPLICIT_VARIANT_PROFILE_ONLY")
    if profile.configuration_sha256!=cast(_Digest598,configuration_digest)(profile.requests,trend_plan=None):
        raise ValueError("MST_598_PROFILE_DIGEST_MISMATCH")
    inventory=evaluate_variants589(inputs,requests=profile.requests)
    evidence=inventory_evidence590(inventory)
    return CrossZonePreview598(mode,inventory,evidence,group_origins592(inputs,evidence),
        select_candidates594(inputs,evidence),inspect_conflicts595(inputs,evidence))
