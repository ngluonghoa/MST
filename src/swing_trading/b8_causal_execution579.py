"""§579 B8 explicit raw causal phase/event chain, candidate evidence only."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Callable, Protocol, cast

from .b1_market506 import B1MarketWindow506, B1MarketIngredient506, _validate506, _market506
from .b1_market507 import _lineage507
from .b4_risk542 import B4RiskTerms542, _rates542
from .feature_engine460 import inspect_target_d1_atr
from decimal import localcontext
from .b4_entry543 import B4EntryTerms543
from .b4_risk542 import _nonnegative542
from decimal import ROUND_FLOOR
from .b8_price_band426 import B8PriceBand426, B8PriceBandResult426, inspect_band426, validate_band426
from .b8_settlement427 import B8SettlementPlan427, B8SettlementResult427, inspect_settlement427, validate_settlement427
from .b8_portfolio429 import B8PortfolioPlan429, B8PortfolioResult429, inspect_portfolio429, validate_portfolio429
from .b2_context516 import Rows516
from .b8_liquidity428 import B8LiquidityPlan428, B8LiquidityResult428, inspect_liquidity428, validate_liquidity428
from .b2_context516 import history516
from .causal_structure_geometry import _source_identity
from .s1_context_preview439 import S1State439
from .b2_context516 import eligible516, rows516, sequence516
from .b8_base_preview415 import B8BasePlan415, B8ConfirmPlan418, B8Ingredient415, B8Preview415, B8State415, inspect_b8_preview
from .causal_structure_geometry import _cross_tf_identity
from .contracts import Strategy
from .phase_input_routing369 import RoutedPhaseInputs
from .market_data import PriceBasis, Timeframe
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B8BoundPlan579:
    prior: B8BasePlan415
    policy_version: str
    known_at_utc: datetime
    early_event_id: str
    early_revision: str
    early_known_at_utc: datetime
    rf_event_id: str
    rf_revision: str
    rf_known_at_utc: datetime


@dataclass(frozen=True)
class B8BoundIngredient579:
    state: RangeState385
    reason: str
    private_prior: B8Ingredient415
    private_r0_bar: CanonicalCandleV12 | None = None
    private_rc_bar: CanonicalCandleV12 | None = None
    private_early_bar: CanonicalCandleV12 | None = None
    private_rf_bar: CanonicalCandleV12 | None = None
    private_pivot: Decimal | None = None
    private_floor: Decimal | None = None


class _Preview579(Protocol):
    def __call__(self, inputs: BaselineResolvedInputs, *, strategy: Strategy,
                 variant_id: str, plan: B8BasePlan415) -> B8Preview415: ...


def _validate579(p: B8BoundPlan579) -> None:
    if type(p) is not B8BoundPlan579 or type(p.prior) is not B8BasePlan415:
        raise ValueError("MST_579_EXACT_PRIOR")
    g = p.prior
    if type(g.rf) is not B8ConfirmPlan418 or g.near is None or g.early is None:
        raise ValueError("MST_579_EXPLICIT_PHASE_PLANS")
    if g.strict_candidate_evidence or any(x is not None for x in
            (g.rf.risk,g.rf.extension,g.rf.band,g.rf.settlement,g.rf.liquidity,g.rf.portfolio)):
        raise ValueError("MST_579_SEPARATE_POST_SIGNAL_EXECUTION")
    if any(type(v) is not str or not v.strip() for v in
            (p.policy_version,p.early_event_id,p.early_revision,p.rf_event_id,p.rf_revision)):
        raise ValueError("MST_579_EXPLICIT_POLICY_EVENT_REVISION")
    if any(type(v) is not datetime or v.utcoffset()!=timedelta(0) for v in
            (p.known_at_utc,p.early_known_at_utc,p.rf_known_at_utc)):
        raise ValueError("MST_579_EXACT_UTC_CLOCK")


def _event579(bar: CanonicalCandleV12, event: str, revision: str, known: datetime) -> bool:
    return (bar.market_bar_key.price_basis is PriceBasis.RAW
            and bar.source_event_ids.count(event)==1
            and bar.observation_revision.source_revision_or_payload_digest==revision
            and bar.verified_at_utc==known)


def _bars579(inputs: BaselineResolvedInputs, p: B8BoundPlan579) -> tuple[CanonicalCandleV12,...] | None:
    g = p.prior
    if g.rf is None:
        raise ValueError("MST_579_EXPLICIT_RF")
    m15, rows = rows516(inputs,Timeframe.M15), rows516(inputs,g.rf.timeframe)
    i,j = g.target_index,g.rf.breakout_index
    if i+2>=len(m15) or j>=len(rows):
        return None
    rf = eligible516(rows[j],inputs.as_of_utc)
    if rf is None:
        return None
    early = eligible516(m15[i+2],rf.market_bar_key.bar_start_utc)
    if early is None:
        return None
    rc = eligible516(m15[i+1],early.market_bar_key.bar_start_utc)
    if rc is None:
        return None
    r0 = eligible516(m15[i],rc.market_bar_key.bar_start_utc)
    return (r0,rc,early,rf) if r0 is not None else None


def _requirements579(p: B8BoundPlan579, base: B8Ingredient415,
                     early: B8Ingredient415, rf: B8Ingredient415, variant: str) -> bool:
    return (p.prior.rs_stock is not None and base.rs is not None and base.rs.candidate_match is True
            and base.band is not None and base.band.state=="COMPUTED_UNCALIBRATED"
            and rf.rs is not None and rf.rs.candidate_match is True
            and rf.rvol is not None and rf.rvol_candidate_match is True
            and (variant=="B8/BASE" or early.tod_candidate_match is True))


def _bind579(inputs: BaselineResolvedInputs, p: B8BoundPlan579, variant: str,
             proofs: tuple[B8Ingredient415,...]) -> B8BoundIngredient579:
    base, rc, early, rf = proofs
    if any(x.state is not B8State415.MATCH for x in proofs):
        return B8BoundIngredient579(RangeState385.BLOCKED,"B8_PRIOR_PHASE_NOT_MATCHED",rf)
    if not _requirements579(p,base,early,rf,variant):
        return B8BoundIngredient579(RangeState385.MISSING,"B8_MANDATORY_CONTEXT_RS_VOLUME_MISSING",rf)
    bars = _bars579(inputs,p)
    if bars is None:
        return B8BoundIngredient579(RangeState385.BLOCKED,"B8_EXACT_CAUSAL_BARS_UNRESOLVED",rf)
    r0, approach, cross, target = bars
    identity = cast(Callable[[CanonicalCandleV12],tuple[object,...]],_cross_tf_identity)
    if (p.known_at_utc>r0.market_bar_key.bar_start_utc or p.early_event_id==p.rf_event_id
            or not _event579(cross,p.early_event_id,p.early_revision,p.early_known_at_utc)
            or not _event579(target,p.rf_event_id,p.rf_revision,p.rf_known_at_utc)
            or not all(identity(x)==identity(target) for x in bars)):
        return B8BoundIngredient579(RangeState385.BLOCKED,"B8_EVENT_POLICY_OR_SOURCE_SCOPE",rf)
    g = p.prior
    history = sequence516(rows516(inputs,g.timeframe)[g.base_start:g.base_stop],
                          r0.market_bar_key.bar_start_utc)
    if not history or identity(history[0])!=identity(r0) or base.private_resistance is None:
        return B8BoundIngredient579(RangeState385.BLOCKED,"B8_BASE_WITNESS_UNRESOLVED",rf)
    pivot, floor = base.private_resistance, min(x.low for x in history)
    if max(x.high for x in history)!=pivot or not 0<floor<pivot<target.close:
        return B8BoundIngredient579(RangeState385.NONMATCH,"B8_BASE_BOUNDARY_MISMATCH",rf)
    return B8BoundIngredient579(RangeState385.MATCH,"B8_BOUND_CLOSED_PHASES_CANDIDATE_ONLY",
                                rf,r0,approach,cross,target,pivot,floor)


def inspect_b8_bound579_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                variant_id: str, plan: B8BoundPlan579) -> RangeEnginePreview385:
    _validate579(plan)
    a = cast(_Preview579,inspect_b8_preview)(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior).assessments
    if tuple(r.phase for r,_ in a)!=("R0","R_C","R_E","R_F"):
        raise ValueError("MST_579_EXACT_PHASE_ORDER")
    if not all(type(p) is B8Ingredient415 for _,p in a):
        raise ValueError("MST_579_EXACT_PHASE_TYPES")
    return RangeEnginePreview385(a[:-1]+((a[-1][0],_bind579(inputs,plan,variant_id,tuple(p for _,p in a))),))

@dataclass(frozen=True)
class B8MarketPlan580:
    prior: B8BoundPlan579
    r0: B1MarketWindow506
    rf: B1MarketWindow506


@dataclass(frozen=True)
class B8MarketIngredient580:
    state: RangeState385
    reason: str
    private_prior: B8BoundIngredient579
    private_r0_market: B1MarketIngredient506 | None = None
    private_rf_market: B1MarketIngredient506 | None = None


def _market580(inputs: BaselineResolvedInputs, p: B8MarketPlan580,
               prior: B8BoundIngredient579) -> B8MarketIngredient580:
    if prior.state is not RangeState385.MATCH or prior.private_r0_bar is None or prior.private_rf_bar is None:
        return B8MarketIngredient580(RangeState385.BLOCKED,"B8_BOUND_PHASES_NOT_MATCHED",prior)
    g=p.prior.prior
    if g.rs is None or g.rf is None or g.rf.rs is None:
        return B8MarketIngredient580(RangeState385.MISSING,"B8_EXACT_D1_RS_WINDOWS_MISSING",prior)
    cutoff=prior.private_rf_bar.verified_at_utc if g.rf.timeframe is Timeframe.D1 else prior.private_rf_bar.market_bar_key.bar_start_utc
    if cutoff is None:
        return B8MarketIngredient580(RangeState385.BLOCKED,"B8_RF_CLOCK_MISSING",prior)
    market=cast(Callable[[BaselineResolvedInputs,B1MarketWindow506,int,datetime,object],B1MarketIngredient506],_market506)
    a=market(inputs,p.r0,g.rs.stock_stop,prior.private_r0_bar.market_bar_key.bar_start_utc,prior)
    if a.state.value!=RangeState385.MATCH.value:
        return B8MarketIngredient580(RangeState385(a.state.value),a.reason,prior,a)
    b=market(inputs,p.rf,g.rf.rs.stock_stop,cutoff,prior)
    state=RangeState385(b.state.value)
    if state is RangeState385.MATCH and not cast(Callable[[BaselineResolvedInputs,B1MarketWindow506,B1MarketWindow506],bool],_lineage507)(inputs,p.r0,p.rf):
        return B8MarketIngredient580(RangeState385.BLOCKED,"B8_MARKET_DEFINITION_OR_LINEAGE_CHANGED",prior,a,b)
    return B8MarketIngredient580(state,b.reason,prior,a,b)


def inspect_b8_market580_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                variant_id: str, plan: B8MarketPlan580) -> RangeEnginePreview385:
    if type(plan) is not B8MarketPlan580 or type(plan.prior) is not B8BoundPlan579:
        raise ValueError("MST_580_EXACT_PRIOR")
    cast(Callable[[B1MarketWindow506],None],_validate506)(plan.r0)
    cast(Callable[[B1MarketWindow506],None],_validate506)(plan.rf)
    a=inspect_b8_bound579_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior).assessments
    return RangeEnginePreview385(a[:-1]+((a[-1][0],_market580(inputs,plan,a[-1][1])),))

@dataclass(frozen=True)
class B8RiskPlan581:
    prior: B8MarketPlan580
    terms: B4RiskTerms542


@dataclass(frozen=True)
class B8RiskIngredient581:
    state: RangeState385
    reason: str
    private_prior: B8MarketIngredient580
    private_reference: Decimal | None = None
    private_stop: Decimal | None = None
    private_target: Decimal | None = None
    private_atr: Decimal | None = None
    private_net_risk: Decimal | None = None
    private_net_reward: Decimal | None = None
    private_entry_factor: Decimal | None = None
    private_exit_factor: Decimal | None = None


def _validate581(p: B8RiskPlan581) -> None:
    if type(p) is not B8RiskPlan581 or type(p.prior) is not B8MarketPlan580:
        raise ValueError("MST_581_EXACT_MARKET")
    r=p.terms
    if type(r) is not B4RiskTerms542 or type(r.strategy) is not Strategy:
        raise ValueError("MST_581_EXPLICIT_TERMS")
    if type(r.policy_version) is not str or not r.policy_version.strip():
        raise ValueError("MST_581_POLICY_VERSION")
    if type(r.known_at_utc) is not datetime or r.known_at_utc.utcoffset()!=timedelta(0):
        raise ValueError("MST_581_POLICY_CLOCK")
    if type(r.atr_start) is not int or type(r.atr_stop) is not int or not 0<=r.atr_start<=r.atr_stop-15<r.atr_stop<=512:
        raise ValueError("MST_581_EXACT_ATR_WINDOW")
    _rates542(r)


def _net581(p: B4RiskTerms542, prior: B8MarketIngredient580, ref: Decimal,
            atr: Decimal, stop: Decimal, target: Decimal) -> B8RiskIngredient581:
    with localcontext() as ctx:
        ctx.prec=50
        ef=(1+p.buy_fee_rate)*(1+p.buy_slippage_rate)
        xf=(1-p.sell_fee_rate-p.sell_tax_rate)*(1-p.sell_slippage_rate)
        risk=ref*ef-stop*xf
        reward=target*xf-ref*ef
        if not 0<stop<ref<target or risk<=0:
            return B8RiskIngredient581(RangeState385.NONMATCH,"B8_INVALID_MEASURED_REWARD_GEOMETRY",prior)
        k=p.candidate_min_net_rr
        state=RangeState385.NONMATCH if reward<=0 else RangeState385.DISTANCE if k is None else RangeState385.MATCH if reward>=k*risk else RangeState385.NONMATCH
    return B8RiskIngredient581(state,"B8_MEASURED_BASE_NET_RISK_CANDIDATE_ONLY",prior,
                               ref,stop,target,atr,risk,reward,ef,xf)


def _risk581(inputs: BaselineResolvedInputs,p: B8RiskPlan581,strategy: Strategy,
             prior: B8MarketIngredient580) -> B8RiskIngredient581:
    b,r=prior.private_prior,p.terms
    bar=b.private_rf_bar
    if prior.state is not RangeState385.MATCH or bar is None or r.strategy is not strategy:
        return B8RiskIngredient581(RangeState385.BLOCKED,"B8_MARKET_OR_STRATEGY_NOT_MATCHED",prior)
    if r.known_at_utc>bar.market_bar_key.bar_start_utc:
        return B8RiskIngredient581(RangeState385.BLOCKED,"B8_RISK_POLICY_KNOWN_TOO_LATE",prior)
    atr=cast(Callable[[BaselineResolvedInputs,B4RiskTerms542,CanonicalCandleV12],Decimal|None],inspect_target_d1_atr)(inputs,r,bar)
    pivot,floor=b.private_pivot,b.private_floor
    if atr is None or atr<=0 or pivot is None or floor is None:
        return B8RiskIngredient581(RangeState385.BLOCKED,"B8_LATEST_ATR_OR_BASE_UNRESOLVED",prior)
    with localcontext() as ctx:
        ctx.prec=50
        return _net581(r,prior,bar.close,atr,floor-r.candidate_stop_buffer_atr*atr,pivot+(pivot-floor))


def inspect_b8_risk581_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                               variant_id: str, plan: B8RiskPlan581) -> RangeEnginePreview385:
    _validate581(plan)
    a=inspect_b8_market580_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior).assessments
    return RangeEnginePreview385(a[:-1]+((a[-1][0],_risk581(inputs,plan,strategy,a[-1][1])),))

@dataclass(frozen=True)
class B8EntryPlan582:
    prior: B8RiskPlan581
    terms: B4EntryTerms543


@dataclass(frozen=True)
class B8EntryIngredient582:
    state: RangeState385
    reason: str
    private_prior: B8RiskIngredient581
    private_atr_cap: Decimal | None = None
    private_rr_cap: Decimal | None = None
    private_max_entry: Decimal | None = None


def _entry582(p: B8EntryPlan582,r: B8RiskIngredient581) -> B8EntryIngredient582:
    if r.state is not RangeState385.MATCH:
        return B8EntryIngredient582(r.state,"B8_MEASURED_RISK_NOT_MATCHED",r)
    b=r.private_prior.private_prior
    ref,stop,target,atr=r.private_reference,r.private_stop,r.private_target,r.private_atr
    ef,xf=r.private_entry_factor,r.private_exit_factor
    pivot,bar=b.private_pivot,b.private_rf_bar
    k,ext=p.prior.terms.candidate_min_net_rr,p.terms.candidate_max_extension_atr
    if bar is None or ref!=bar.close or p.terms.known_at_utc>bar.market_bar_key.bar_start_utc:
        return B8EntryIngredient582(RangeState385.BLOCKED,"B8_ENTRY_POLICY_OR_REFERENCE_NOT_CAUSAL",r)
    if ref is None or stop is None or target is None or atr is None or pivot is None or ef is None or xf is None or k is None:
        return B8EntryIngredient582(RangeState385.BLOCKED,"B8_ENTRY_LEVELS_MISSING",r)
    if ef<=0 or xf<=0 or k<=0 or atr<=0:
        return B8EntryIngredient582(RangeState385.BLOCKED,"B8_ENTRY_INVALID_COST_OR_ATR",r)
    if ext is None:
        return B8EntryIngredient582(RangeState385.DISTANCE,"B8_EXPLICIT_EXTENSION_NOT_SUPPLIED",r)
    with localcontext() as ctx:
        ctx.prec=50
        ctx.rounding=ROUND_FLOOR
        chase=pivot+ext*atr
        rr=(target+k*stop)*xf/((1+k)*ef)
        cap=min(chase,rr)
    state=RangeState385.MATCH if pivot<ref<=cap else RangeState385.NONMATCH
    return B8EntryIngredient582(state,"B8_ANTI_CHASE_ENTRY_CANDIDATE_ONLY",r,chase,rr,cap)


def inspect_b8_entry582_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                variant_id: str, plan: B8EntryPlan582) -> RangeEnginePreview385:
    if type(plan) is not B8EntryPlan582 or type(plan.prior) is not B8RiskPlan581:
        raise ValueError("MST_582_EXACT_RISK")
    e=plan.terms
    if type(e) is not B4EntryTerms543 or type(e.policy_version) is not str or not e.policy_version.strip():
        raise ValueError("MST_582_EXPLICIT_POLICY")
    if type(e.known_at_utc) is not datetime or e.known_at_utc.utcoffset()!=timedelta(0):
        raise ValueError("MST_582_POLICY_CLOCK")
    if e.candidate_max_extension_atr is not None and not _nonnegative542(e.candidate_max_extension_atr):
        raise ValueError("MST_582_EXPLICIT_EXTENSION")
    a=inspect_b8_risk581_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior).assessments
    return RangeEnginePreview385(a[:-1]+((a[-1][0],_entry582(plan,a[-1][1])),))

@dataclass(frozen=True)
class B8SessionPlan583:
    prior: B8EntryPlan582
    target_index: int
    d1_stop: int


@dataclass(frozen=True)
class B8SessionIngredient583:
    state: RangeState385
    reason: str
    private_prior: B8EntryIngredient582
    private_candidate: CanonicalCandleV12 | None = None


def _session583(inputs: BaselineResolvedInputs,p: B8SessionPlan583,
                entry: B8EntryIngredient582) -> B8SessionIngredient583:
    risk=entry.private_prior
    bound=risk.private_prior.private_prior
    g=p.prior.prior.prior.prior.prior
    rf=g.rf
    bar=bound.private_rf_bar
    if rf is None or bar is None or entry.state is not RangeState385.MATCH:
        return B8SessionIngredient583(RangeState385.BLOCKED,"B8_RF_ENTRY_NOT_MATCHED",entry)
    if type(p.target_index) is not int or not rf.breakout_index<p.target_index<512:
        raise ValueError("MST_583_LATER_EXACT_INDEX")
    expected=p.prior.prior.terms.atr_stop+(1 if rf.timeframe is Timeframe.D1 else 0)
    if type(p.d1_stop) is not int or p.d1_stop!=expected:
        raise ValueError("MST_583_FROZEN_D1_CONTEXT")
    rows=rows516(inputs,rf.timeframe)
    if p.target_index>=len(rows):
        return B8SessionIngredient583(RangeState385.MISSING,"B8_LATER_RAW_BAR_MISSING",entry)
    target=eligible516(rows[p.target_index],inputs.as_of_utc)
    if target is None or eligible516(rows[rf.breakout_index],inputs.as_of_utc)!=bar:
        return B8SessionIngredient583(RangeState385.BLOCKED,"B8_LATER_BAR_OR_RF_UNRESOLVED",entry)
    cutoff=target.market_bar_key.bar_start_utc
    known=bar.verified_at_utc
    if known is None or cutoff<=known or any(x.market_bar_key.bar_start_utc>=known for x in rows[rf.breakout_index+1:p.target_index]):
        return B8SessionIngredient583(RangeState385.BLOCKED,"B8_NOT_FIRST_LATER_CAUSAL_BAR",entry)
    path=sequence516(rows[rf.breakout_index:p.target_index],cutoff)
    identity=cast(Callable[[CanonicalCandleV12],tuple[object,...]],_source_identity)
    if not path or target.market_bar_key.price_basis is not PriceBasis.RAW or identity(path[0])!=identity(target):
        return B8SessionIngredient583(RangeState385.BLOCKED,"B8_LATER_RAW_SOURCE_PATH_MISMATCH",entry)
    daily,state=history516(rows516(inputs,Timeframe.D1),p.d1_stop-1,p.d1_stop,target)
    if daily is None:
        return B8SessionIngredient583(RangeState385.MISSING if state is S1State439.MISSING else RangeState385.BLOCKED,
                                      "B8_LATER_D1_CONTEXT_CHANGED",entry)
    pivot,stop=bound.private_pivot,risk.private_stop
    if pivot is None or stop is None:
        return B8SessionIngredient583(RangeState385.BLOCKED,"B8_INVALIDATION_LEVELS_MISSING",entry)
    if any(x.close<=pivot or x.low<=stop for x in path[1:]+[target]):
        return B8SessionIngredient583(RangeState385.NONMATCH,"B8_BREAKOUT_INVALIDATED_BEFORE_ENTRY",entry)
    return B8SessionIngredient583(RangeState385.MATCH,"B8_FIRST_LATER_RAW_CLOSE_ONLY",entry,target)


def inspect_b8_session583_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                  variant_id: str, plan: B8SessionPlan583) -> RangeEnginePreview385:
    if type(plan) is not B8SessionPlan583 or type(plan.prior) is not B8EntryPlan582:
        raise ValueError("MST_583_EXACT_ENTRY")
    a=inspect_b8_entry582_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior).assessments
    return RangeEnginePreview385(a[:-1]+((a[-1][0],_session583(inputs,plan,a[-1][1])),))

@dataclass(frozen=True)
class B8GridPlan584:
    prior: B8SessionPlan583
    band: B8PriceBand426


@dataclass(frozen=True)
class B8GridIngredient584:
    state: RangeState385
    reason: str
    private_prior: B8SessionIngredient583
    private_band: B8PriceBandResult426 | None = None
    private_risk: B8RiskIngredient581 | None = None


class _Band584(Protocol):
    def __call__(self,target: CanonicalCandleV12,p: B8PriceBand426,*,max_entry: Decimal) -> B8PriceBandResult426: ...


def _grid584(p: B8GridPlan584,s: B8SessionIngredient583) -> B8GridIngredient584:
    target=s.private_candidate
    entry=s.private_prior
    risk=entry.private_prior
    if s.state is not RangeState385.MATCH or target is None:
        return B8GridIngredient584(RangeState385.BLOCKED if s.state is RangeState385.MATCH else s.state,"B8_LATER_SESSION_NOT_MATCHED",s)
    cap,stop,take,atr=entry.private_max_entry,risk.private_stop,risk.private_target,risk.private_atr
    if cap is None or stop is None or take is None or atr is None:
        return B8GridIngredient584(RangeState385.BLOCKED,"B8_FROZEN_LEVELS_MISSING",s)
    band=cast(_Band584,inspect_band426)(target,p.band,max_entry=cap)
    if band.state=="BLOCKED":
        return B8GridIngredient584(RangeState385.BLOCKED,band.reason,s,band)
    if band.candidate_match is not True:
        return B8GridIngredient584(RangeState385.NONMATCH,"B8_LATER_PRICE_GRID_NONMATCH",s,band)
    later=_net581(p.prior.prior.prior.terms,risk.private_prior,target.close,atr,stop,take)
    return B8GridIngredient584(later.state,"B8_LATER_COST_RISK_CANDIDATE_ONLY",s,band,later)


def inspect_b8_grid584_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                               variant_id: str, plan: B8GridPlan584) -> RangeEnginePreview385:
    if type(plan) is not B8GridPlan584 or type(plan.prior) is not B8SessionPlan583:
        raise ValueError("MST_584_EXACT_SESSION")
    cast(Callable[[B8PriceBand426],None],validate_band426)(plan.band)
    a=inspect_b8_session583_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior).assessments
    return RangeEnginePreview385(a[:-1]+((a[-1][0],_grid584(plan,a[-1][1])),))

@dataclass(frozen=True)
class B8LaterSettlementPlan585:
    prior: B8GridPlan584
    settlement: B8SettlementPlan427


@dataclass(frozen=True)
class B8LaterSettlementIngredient585:
    state: RangeState385
    reason: str
    private_prior: B8GridIngredient584
    private_settlement: B8SettlementResult427 | None = None


class _Settlement585(Protocol):
    def __call__(self,target: CanonicalCandleV12,p: B8SettlementPlan427,*,strategy: Strategy) -> B8SettlementResult427: ...


def _settle585(p: B8LaterSettlementPlan585,g: B8GridIngredient584,
               strategy: Strategy) -> B8LaterSettlementIngredient585:
    target=g.private_prior.private_candidate
    if g.state is not RangeState385.MATCH or target is None:
        return B8LaterSettlementIngredient585(RangeState385.BLOCKED if g.state is RangeState385.MATCH else g.state,"B8_LATER_GRID_NOT_MATCHED",g)
    r=cast(_Settlement585,inspect_settlement427)(target,p.settlement,strategy=strategy)
    state=RangeState385.BLOCKED if r.state=="BLOCKED" else RangeState385.MATCH if r.candidate_match is True else RangeState385.NONMATCH
    return B8LaterSettlementIngredient585(state,r.reason,g,r)


def inspect_b8_settlement585_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                     variant_id: str, plan: B8LaterSettlementPlan585) -> RangeEnginePreview385:
    if type(plan) is not B8LaterSettlementPlan585 or type(plan.prior) is not B8GridPlan584:
        raise ValueError("MST_585_EXACT_GRID")
    cast(Callable[[B8SettlementPlan427],None],validate_settlement427)(plan.settlement)
    a=inspect_b8_grid584_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior).assessments
    return RangeEnginePreview385(a[:-1]+((a[-1][0],_settle585(plan,a[-1][1],strategy)),))

@dataclass(frozen=True)
class B8LaterLiquidityPlan586:
    prior: B8LaterSettlementPlan585
    liquidity: B8LiquidityPlan428


@dataclass(frozen=True)
class B8LaterLiquidityIngredient586:
    state: RangeState385
    reason: str
    private_prior: B8LaterSettlementIngredient585
    private_liquidity: B8LiquidityResult428 | None = None


class _Liquidity586(Protocol):
    def __call__(self,daily: Rows516,target: CanonicalCandleV12,p: B8LiquidityPlan428,*,strategy: Strategy) -> B8LiquidityResult428: ...


def _result_state586(state: str, match: bool | None) -> RangeState385:
    if state=="BLOCKED":
        return RangeState385.BLOCKED
    if state=="MISSING_INPUT":
        return RangeState385.MISSING
    if match is None:
        return RangeState385.DISTANCE
    return RangeState385.MATCH if match else RangeState385.NONMATCH


def _liquid586(inputs: BaselineResolvedInputs,p: B8LaterLiquidityPlan586,
                prior: B8LaterSettlementIngredient585,strategy: Strategy) -> B8LaterLiquidityIngredient586:
    target=prior.private_prior.private_prior.private_candidate
    if prior.state is not RangeState385.MATCH or target is None:
        return B8LaterLiquidityIngredient586(RangeState385.BLOCKED if prior.state is RangeState385.MATCH else prior.state,"B8_SETTLEMENT_NOT_MATCHED",prior)
    if p.liquidity.stop!=p.prior.prior.prior.d1_stop:
        return B8LaterLiquidityIngredient586(RangeState385.BLOCKED,"B8_LIQUIDITY_CONTEXT_NOT_BOUND",prior)
    r=cast(_Liquidity586,inspect_liquidity428)(rows516(inputs,Timeframe.D1),target,p.liquidity,strategy=strategy)
    return B8LaterLiquidityIngredient586(_result_state586(r.state,r.candidate_match),r.reason,prior,r)


def inspect_b8_liquidity586_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                    variant_id: str, plan: B8LaterLiquidityPlan586) -> RangeEnginePreview385:
    if type(plan) is not B8LaterLiquidityPlan586 or type(plan.prior) is not B8LaterSettlementPlan585:
        raise ValueError("MST_586_EXACT_SETTLEMENT")
    cast(Callable[[B8LiquidityPlan428],None],validate_liquidity428)(plan.liquidity)
    a=inspect_b8_settlement585_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior).assessments
    return RangeEnginePreview385(a[:-1]+((a[-1][0],_liquid586(inputs,plan,a[-1][1],strategy)),))

@dataclass(frozen=True)
class B8LaterPortfolioPlan587:
    prior: B8LaterLiquidityPlan586
    portfolio: B8PortfolioPlan429


@dataclass(frozen=True)
class B8LaterPortfolioIngredient587:
    state: RangeState385
    reason: str
    private_prior: B8LaterLiquidityIngredient586
    private_portfolio: B8PortfolioResult429 | None = None


class _Budget587(Protocol):
    def __call__(self,target: CanonicalCandleV12,p: B8PortfolioPlan429,*,strategy: Strategy,
                 shares: int,net_risk: Decimal|None,buy_fee_rate: Decimal) -> B8PortfolioResult429: ...


def _portfolio587(p: B8LaterPortfolioPlan587,l: B8LaterLiquidityIngredient586,
                  strategy: Strategy) -> B8LaterPortfolioIngredient587:
    if l.state is not RangeState385.MATCH:
        return B8LaterPortfolioIngredient587(l.state,"B8_LIQUIDITY_NOT_MATCHED",l)
    settlement=l.private_prior
    grid=settlement.private_prior
    target=grid.private_prior.private_candidate
    risk=grid.private_risk
    if (settlement.state is not RangeState385.MATCH or settlement.private_settlement is None
            or settlement.private_settlement.candidate_match is not True or l.private_liquidity is None
            or l.private_liquidity.candidate_match is not True or grid.state is not RangeState385.MATCH):
        return B8LaterPortfolioIngredient587(RangeState385.BLOCKED,"B8_INCOMPLETE_EXECUTION_PREDECESSOR",l)
    if target is None or risk is None or risk.state is not RangeState385.MATCH or risk.private_reference!=target.close or risk.private_entry_factor is None:
        return B8LaterPortfolioIngredient587(RangeState385.BLOCKED,"B8_LATER_RISK_NOT_BOUND",l)
    with localcontext() as ctx:
        ctx.prec=50
        cost=risk.private_entry_factor-1
    r=cast(_Budget587,inspect_portfolio429)(target,p.portfolio,strategy=strategy,
        shares=p.prior.liquidity.order_shares,net_risk=risk.private_net_risk,buy_fee_rate=cost)
    return B8LaterPortfolioIngredient587(_result_state586(r.state,r.candidate_match),r.reason,l,r)


def inspect_b8_portfolio587_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                     variant_id: str, plan: B8LaterPortfolioPlan587) -> RangeEnginePreview385:
    if type(plan) is not B8LaterPortfolioPlan587 or type(plan.prior) is not B8LaterLiquidityPlan586:
        raise ValueError("MST_587_EXACT_LIQUIDITY")
    cast(Callable[[B8PortfolioPlan429],None],validate_portfolio429)(plan.portfolio)
    a=inspect_b8_liquidity586_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior).assessments
    return RangeEnginePreview385(a[:-1]+((a[-1][0],_portfolio587(plan,a[-1][1],strategy)),))


@dataclass(frozen=True)
class B8StrictPlan588:
    scenario: B8LaterPortfolioPlan587


@dataclass(frozen=True)
class B8StrictIngredient588:
    state: RangeState385
    reason: str
    private_ingredient: object | None = None
    candidate_evidence_complete: bool = False
    mandatory_gaps: tuple[str,...] = ()


def _chain588(proof: object) -> tuple[object,...]:
    result=[]
    value=proof
    for cls in (B8LaterPortfolioIngredient587,B8LaterLiquidityIngredient586,
                B8LaterSettlementIngredient585,B8GridIngredient584,B8SessionIngredient583,
                B8EntryIngredient582,B8RiskIngredient581,B8MarketIngredient580,B8BoundIngredient579):
        if type(value) is not cls or getattr(value,"state",None) is not RangeState385.MATCH:
            return ()
        result.append(value)
        value=getattr(value,"private_prior",None)
    return tuple(result)


def _final588(proof: object) -> bool:
    chain=_chain588(proof)
    if not chain:
        return False
    budget,liquid,settled,grid,session,entry,risk,market,bound=chain
    for value,field,cls in ((budget,"private_portfolio",B8PortfolioResult429),
                            (liquid,"private_liquidity",B8LiquidityResult428),
                            (settled,"private_settlement",B8SettlementResult427),
                            (grid,"private_band",B8PriceBandResult426)):
        item=getattr(value,field,None)
        if type(item) is not cls or getattr(item,"candidate_match",None) is not True:
            return False
    g=cast(B8GridIngredient584,grid)
    r=cast(B8RiskIngredient581,risk)
    e=cast(B8EntryIngredient582,entry)
    b=cast(B8BoundIngredient579,bound)
    m=cast(B8MarketIngredient580,market)
    target=cast(B8SessionIngredient583,session).private_candidate
    later=g.private_risk
    rf=b.private_rf_bar
    if target is None or rf is None or later is None or rf.verified_at_utc is None:
        return False
    return (later.state is RangeState385.MATCH and later.private_prior==r.private_prior
            and later.private_reference==target.close and r.private_reference==rf.close
            and later.private_stop==r.private_stop and later.private_target==r.private_target
            and later.private_atr==r.private_atr and later.private_net_risk is not None
            and later.private_net_reward is not None and e.private_max_entry is not None
            and target.close<=e.private_max_entry and rf.verified_at_utc<target.market_bar_key.bar_start_utc
            and all(type(x) is B1MarketIngredient506 and x.state is S1State439.MATCH
                    for x in (m.private_r0_market,m.private_rf_market) if x is not None)
            and m.private_r0_market is not None and m.private_rf_market is not None)


def _phase588(phase: str, proof: object, variant: str) -> bool:
    if phase=="R_F":
        return _final588(proof)
    if type(proof) is not B8Ingredient415:
        return False
    if phase=="R0":
        return (proof.private_resistance is not None and proof.private_atr is not None
                and proof.width_atr is not None and proof.rs is not None
                and proof.rs.candidate_match is True and proof.band is not None
                and proof.band.state=="COMPUTED_UNCALIBRATED")
    if phase=="R_C":
        return proof.distance_atr is not None
    return variant=="B8/BASE" or proof.tod_candidate_match is True


def inspect_b8_strict588_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                  variant_id: str, plan: B8StrictPlan588) -> RangeEnginePreview385:
    if type(plan) is not B8StrictPlan588 or type(plan.scenario) is not B8LaterPortfolioPlan587:
        raise ValueError("MST_588_EXACT_SCENARIO")
    if variant_id not in ("B8/BASE","B8/INTRADAY_RVOL_TOD_PENDING"):
        raise ValueError("MST_588_EXACT_VARIANT")
    a=inspect_b8_portfolio587_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.scenario).assessments
    if tuple(r.phase for r,_ in a)!=("R0","R_C","R_E","R_F"):
        raise ValueError("MST_588_EXACT_PHASE_ORDER")
    previous=True
    out=[]
    for route,proof in a:
        if (type(route) is not RoutedPhaseInputs or route.zone_id!="B8"
                or route.strategy is not strategy or route.variant_id!=variant_id
                or (route.phase=="R_F" and route.selected_frame not in (Timeframe.H1,Timeframe.D1))):
            raise ValueError("MST_588_EXACT_ROUTE_SCOPE")
        raw=getattr(proof,"state",None)
        state=RangeState385(cast(RangeState385 | B8State415,raw).value) if type(raw) in (RangeState385,B8State415) else RangeState385.BLOCKED
        complete=previous and state is RangeState385.MATCH and _phase588(route.phase,proof,variant_id)
        if complete:
            result=B8StrictIngredient588(state,"STRICT_CANDIDATE_EVIDENCE_ONLY",proof,True)
        else:
            blocked=RangeState385.BLOCKED if not previous else RangeState385.MISSING if state is RangeState385.MATCH else state
            result=B8StrictIngredient588(blocked,"MANDATORY_PHASE_EVIDENCE_INCOMPLETE",proof,
                                         mandatory_gaps=("EVIDENCE_"+route.phase,))
        out.append((route,result))
        previous=complete
    return RangeEnginePreview385(tuple(out))
