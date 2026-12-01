"""§572 B7 exact support-floor stop and structural net reward/risk candidate."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal, localcontext
from typing import Protocol, cast

from .b2_context516 import B2PivotPolicy516, history516, pivot516, rows516, sequence516, _policy516
from .b4_risk542 import B4RiskTerms542, _rates542
from .b7_market571 import B7MarketPlan571, B7MarketIngredient571, inspect_b7_market571_preview
from .causal_structure_geometry import StructureSide
from .contracts import Strategy
from .feature_engine460 import inspect_target_d1_atr
from .market_data import Timeframe
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .s1_context_preview439 import S1State439
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B7RiskPlan572:
    prior: B7MarketPlan571
    terms: B4RiskTerms542
    resistance_start: int
    resistance_index: int
    resistance_policy: B2PivotPolicy516


@dataclass(frozen=True)
class B7RiskIngredient572:
    state: RangeState385
    reason: str
    private_prior: B7MarketIngredient571
    private_reference: Decimal | None = None
    private_stop: Decimal | None = None
    private_target: Decimal | None = None
    private_atr: Decimal | None = None
    private_net_risk: Decimal | None = None
    private_net_reward: Decimal | None = None
    private_net_rr: Decimal | None = None
    private_entry_factor: Decimal | None = None
    private_exit_factor: Decimal | None = None
    private_upper_pivot: Decimal | None = None
    private_base_floor: Decimal | None = None


class _ATR572(Protocol):
    def __call__(self, inputs: BaselineResolvedInputs, p: B4RiskTerms542,
                 target: CanonicalCandleV12) -> Decimal | None: ...


def _validate572(p: B7RiskPlan572) -> None:
    if type(p) is not B7RiskPlan572 or type(p.prior) is not B7MarketPlan571:
        raise ValueError("MST_572_EXACT_PRIOR")
    r = p.terms
    if type(r) is not B4RiskTerms542 or type(r.strategy) is not Strategy:
        raise ValueError("MST_572_EXPLICIT_STRATEGY_TERMS")
    if type(r.policy_version) is not str or not r.policy_version.strip():
        raise ValueError("MST_572_EXPLICIT_POLICY")
    if type(r.known_at_utc) is not datetime or r.known_at_utc.utcoffset() != timedelta(0):
        raise ValueError("MST_572_POLICY_CLOCK")
    if any(type(i) is not int for i in (r.atr_start,r.atr_stop)):
        raise ValueError("MST_572_EXACT_ATR_INDICES")
    if not 0 <= r.atr_start < r.atr_stop <= 512 or r.atr_stop-r.atr_start < 15:
        raise ValueError("MST_572_BOUNDED_ATR")
    _rates542(r)
    _policy516(p.resistance_policy)
    if any(type(i) is not int for i in (p.resistance_start,p.resistance_index)):
        raise ValueError("MST_572_EXACT_RESISTANCE")
    if not 0 <= p.resistance_start <= p.resistance_index-p.resistance_policy.left_count:
        raise ValueError("MST_572_RESISTANCE_LEFT_WITNESS")
    if not p.resistance_index+p.resistance_policy.right_count < r.atr_stop:
        raise ValueError("MST_572_RESISTANCE_RIGHT_WITNESS")


def _resistance572(inputs: BaselineResolvedInputs, p: B7RiskPlan572,
                   target: CanonicalCandleV12) -> tuple[Decimal | None,RangeState385]:
    rows,state = history516(rows516(inputs,Timeframe.D1),p.resistance_start,p.terms.atr_stop,target)
    if rows is None:
        return None,RangeState385.MISSING if state is S1State439.MISSING else RangeState385.BLOCKED
    cutoff = target.market_bar_key.bar_start_utc
    i = p.resistance_index-p.resistance_start
    pivot,state = pivot516(rows,i,p.resistance_policy,StructureSide.HIGH,cutoff)
    if state is not S1State439.MATCH or pivot.pivot_price is None:
        return None,RangeState385.BLOCKED if state is S1State439.BLOCKED else RangeState385.NONMATCH
    bars = sequence516(rows,cutoff)
    if bars is None:
        return None,RangeState385.BLOCKED
    level = pivot.pivot_price
    if any(b.close > level for b in bars[i+1:]):
        return None,RangeState385.NONMATCH
    return level,RangeState385.MATCH


def _net572(r: B4RiskTerms542, prior: B7MarketIngredient571, ref: Decimal,
            resistance: Decimal, atr: Decimal, base: tuple[Decimal,Decimal]) -> B7RiskIngredient572:
    pivot,floor = base
    with localcontext() as ctx:
        ctx.prec = 50
        stop = floor-r.candidate_stop_buffer_atr*atr
        if not 0 < stop <= floor < pivot < ref < resistance:
            return B7RiskIngredient572(RangeState385.NONMATCH,"RF_INVALID_LONG_GEOMETRY",prior,
                ref,stop,resistance,atr,private_upper_pivot=pivot,private_base_floor=floor)
        ef = (1+r.buy_slippage_rate)*(1+r.buy_fee_rate)
        xf = (1-r.sell_slippage_rate)*(1-r.sell_fee_rate-r.sell_tax_rate)
        risk = ref*ef-stop*xf
        reward = resistance*xf-ref*ef
        if risk <= 0:
            return B7RiskIngredient572(RangeState385.BLOCKED,"RF_NONPOSITIVE_NET_RISK",prior)
        ratio = reward/risk
        k = r.candidate_min_net_rr
        if reward <= 0:
            state = RangeState385.NONMATCH
        elif k is None:
            state = RangeState385.DISTANCE
        else:
            state = RangeState385.MATCH if reward >= k*risk else RangeState385.NONMATCH
    return B7RiskIngredient572(state,"RF_SUPPORT_FLOOR_NET_RR_CANDIDATE_ONLY",prior,
        ref,stop,resistance,atr,risk,reward,ratio,ef,xf,pivot,floor)


def _risk572(inputs: BaselineResolvedInputs, p: B7RiskPlan572, strategy: Strategy,
             prior: B7MarketIngredient571) -> B7RiskIngredient572:
    if prior.state is not RangeState385.MATCH:
        return B7RiskIngredient572(RangeState385.BLOCKED,"RF_MARKET_NOT_MATCHED",prior)
    bound,r = prior.private_prior,p.terms
    target=bound.private_rf_bar
    if target is None or r.strategy is not strategy or p.prior.prior.prior.rf is None or target.market_bar_key.timeframe is not p.prior.prior.prior.rf.timeframe:
        return B7RiskIngredient572(RangeState385.BLOCKED,"RF_EXACT_SCOPE_UNRESOLVED",prior)
    if r.known_at_utc > target.market_bar_key.bar_start_utc:
        return B7RiskIngredient572(RangeState385.BLOCKED,"RF_POLICY_KNOWN_TOO_LATE",prior)
    atr = cast(_ATR572,inspect_target_d1_atr)(inputs,r,target)
    if atr is None or atr <= 0:
        return B7RiskIngredient572(RangeState385.BLOCKED,"RF_LATEST_D1_ATR_UNRESOLVED",prior)
    pivot,floor=bound.private_pivot,bound.private_floor
    if pivot is None or floor is None:
        return B7RiskIngredient572(RangeState385.BLOCKED,"RF_SUPPORT_FLOOR_UNRESOLVED",prior)
    resistance,state = _resistance572(inputs,p,target)
    if resistance is None:
        return B7RiskIngredient572(state,"RF_CAUSAL_RESISTANCE_UNRESOLVED",prior)
    return _net572(r,prior,target.close,resistance,atr,(pivot,floor))


def inspect_b7_risk572_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                               variant_id: str, plan: B7RiskPlan572) -> RangeEnginePreview385:
    _validate572(plan)
    preview = inspect_b7_market571_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    route,prior = preview.assessments[-1]
    if type(prior) is not B7MarketIngredient571:
        raise ValueError("MST_572_EXACT_MARKET_PROOF")
    return RangeEnginePreview385(preview.assessments[:-1]+((route,_risk572(inputs,plan,strategy,prior)),))
