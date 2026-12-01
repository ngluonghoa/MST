"""§563 B6 exact base-floor stop and structural net reward/risk candidate."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal, localcontext
from typing import Protocol, cast

from .b2_context516 import B2PivotPolicy516, history516, pivot516, rows516, sequence516, _policy516
from .b4_risk542 import B4RiskTerms542, _rates542
from .b6_baseline_preview387 import B6EnginePlan387
from .b6_volume562 import B6VolumePlan562, B6VolumeIngredient562, _frame562, inspect_b6_volume562_preview
from .causal_structure_geometry import StructureSide
from .contracts import Strategy
from .feature_engine460 import inspect_target_d1_atr
from .market_data import Timeframe
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .s1_context_preview439 import S1State439
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B6RiskPlan563:
    prior: B6VolumePlan562
    terms: B4RiskTerms542
    resistance_start: int
    resistance_index: int
    resistance_policy: B2PivotPolicy516


@dataclass(frozen=True)
class B6RiskIngredient563:
    state: RangeState385
    reason: str
    private_prior: B6VolumeIngredient562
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


class _ATR563(Protocol):
    def __call__(self, inputs: BaselineResolvedInputs, p: B4RiskTerms542,
                 target: CanonicalCandleV12) -> Decimal | None: ...


def _validate563(p: B6RiskPlan563) -> None:
    if type(p) is not B6RiskPlan563 or type(p.prior) is not B6VolumePlan562:
        raise ValueError("MST_563_EXACT_PRIOR")
    r = p.terms
    if type(r) is not B4RiskTerms542 or type(r.strategy) is not Strategy:
        raise ValueError("MST_563_EXPLICIT_STRATEGY_TERMS")
    if type(r.policy_version) is not str or not r.policy_version.strip():
        raise ValueError("MST_563_EXPLICIT_POLICY")
    if type(r.known_at_utc) is not datetime or r.known_at_utc.utcoffset() != timedelta(0):
        raise ValueError("MST_563_POLICY_CLOCK")
    if any(type(i) is not int for i in (r.atr_start,r.atr_stop)):
        raise ValueError("MST_563_EXACT_ATR_INDICES")
    if not 0 <= r.atr_start < r.atr_stop <= 512 or r.atr_stop-r.atr_start < 15:
        raise ValueError("MST_563_BOUNDED_ATR")
    _rates542(r)
    _policy516(p.resistance_policy)
    if any(type(i) is not int for i in (p.resistance_start,p.resistance_index)):
        raise ValueError("MST_563_EXACT_RESISTANCE")
    if not 0 <= p.resistance_start <= p.resistance_index-p.resistance_policy.left_count:
        raise ValueError("MST_563_RESISTANCE_LEFT_WITNESS")
    if not p.resistance_index+p.resistance_policy.right_count < r.atr_stop:
        raise ValueError("MST_563_RESISTANCE_RIGHT_WITNESS")


def _base_indices563(p: B6VolumePlan562) -> tuple[int,int,int]:
    g = p.prior
    if isinstance(g,B6EnginePlan387):
        return g.d1_start,g.d1_stop,g.d1_start+g.contraction.swings[-1][0]
    pivot = g.upper_pivot
    if pivot is None:
        raise ValueError("MST_563_EXACT_BASE_PIVOT")
    stop = g.target_index+1
    return stop-pivot.base_count,stop,stop-pivot.base_count+pivot.candidate_index


def _base563(inputs: BaselineResolvedInputs, p: B6RiskPlan563,
             target: CanonicalCandleV12) -> tuple[Decimal,Decimal] | None:
    start,stop,upper = _base_indices563(p.prior)
    if not 0 <= start <= upper < stop <= p.terms.atr_stop:
        return None
    history,state = history516(rows516(inputs,Timeframe.D1),start,p.terms.atr_stop,target)
    if history is None or state is not S1State439.MATCH:
        return None
    bars = sequence516(history,target.market_bar_key.bar_start_utc)
    if not bars:
        return None
    floor = min(b.low for b in bars[:stop-start])
    if any(b.close < floor for b in bars[stop-start:]):
        return None
    return bars[upper-start].high,floor


def _resistance563(inputs: BaselineResolvedInputs, p: B6RiskPlan563,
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


def _net563(r: B4RiskTerms542, prior: B6VolumeIngredient562, ref: Decimal,
            resistance: Decimal, atr: Decimal, base: tuple[Decimal,Decimal]) -> B6RiskIngredient563:
    pivot,floor = base
    with localcontext() as ctx:
        ctx.prec = 50
        stop = floor-r.candidate_stop_buffer_atr*atr
        if not 0 < stop <= floor < pivot < ref < resistance:
            return B6RiskIngredient563(RangeState385.NONMATCH,"RF_INVALID_LONG_GEOMETRY",prior,
                ref,stop,resistance,atr,private_upper_pivot=pivot,private_base_floor=floor)
        ef = (1+r.buy_slippage_rate)*(1+r.buy_fee_rate)
        xf = (1-r.sell_slippage_rate)*(1-r.sell_fee_rate-r.sell_tax_rate)
        risk = ref*ef-stop*xf
        reward = resistance*xf-ref*ef
        if risk <= 0:
            return B6RiskIngredient563(RangeState385.BLOCKED,"RF_NONPOSITIVE_NET_RISK",prior)
        ratio = reward/risk
        k = r.candidate_min_net_rr
        if reward <= 0:
            state = RangeState385.NONMATCH
        elif k is None:
            state = RangeState385.DISTANCE
        else:
            state = RangeState385.MATCH if reward >= k*risk else RangeState385.NONMATCH
    return B6RiskIngredient563(state,"RF_BASE_FLOOR_NET_RR_CANDIDATE_ONLY",prior,
        ref,stop,resistance,atr,risk,reward,ratio,ef,xf,pivot,floor)


def _risk563(inputs: BaselineResolvedInputs, p: B6RiskPlan563, strategy: Strategy,
             prior: B6VolumeIngredient562) -> B6RiskIngredient563:
    if prior.state is not RangeState385.MATCH:
        return B6RiskIngredient563(RangeState385.BLOCKED,"RF_VOLUME_NOT_MATCHED",prior)
    target,r = prior.private_volume_bar,p.terms
    if target is None or r.strategy is not strategy or target.market_bar_key.timeframe is not _frame562(p.prior):
        return B6RiskIngredient563(RangeState385.BLOCKED,"RF_EXACT_SCOPE_UNRESOLVED",prior)
    if r.known_at_utc > target.market_bar_key.bar_start_utc:
        return B6RiskIngredient563(RangeState385.BLOCKED,"RF_POLICY_KNOWN_TOO_LATE",prior)
    atr = cast(_ATR563,inspect_target_d1_atr)(inputs,r,target)
    if atr is None or atr <= 0:
        return B6RiskIngredient563(RangeState385.BLOCKED,"RF_LATEST_D1_ATR_UNRESOLVED",prior)
    base = _base563(inputs,p,target)
    if base is None:
        return B6RiskIngredient563(RangeState385.BLOCKED,"RF_BASE_FLOOR_UNRESOLVED_OR_BROKEN",prior)
    resistance,state = _resistance563(inputs,p,target)
    if resistance is None:
        return B6RiskIngredient563(state,"RF_CAUSAL_RESISTANCE_UNRESOLVED",prior)
    return _net563(r,prior,target.close,resistance,atr,base)


def inspect_b6_risk563_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                               variant_id: str, plan: B6RiskPlan563) -> RangeEnginePreview385:
    _validate563(plan)
    preview = inspect_b6_volume562_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    route,prior = preview.assessments[-1]
    if type(prior) is not B6VolumeIngredient562:
        raise ValueError("MST_563_EXACT_VOLUME_PROOF")
    return RangeEnginePreview385(preview.assessments[:-1]+((route,_risk563(inputs,plan,strategy,prior)),))
