"""§555 B5 structural net risk at independently confirmed RF volume reference."""
from dataclasses import dataclass
from decimal import Decimal, localcontext
from datetime import datetime, timedelta
from typing import Protocol, cast

from .b2_context516 import B2PivotPolicy516, eligible516, history516, pivot516, rows516, sequence516, _policy516
from .b4_risk542 import B4RiskTerms542, _rates542
from .b5_volume554 import B5VolumePlan554, B5VolumeIngredient554, inspect_b5_volume554_preview
from .causal_structure_geometry import StructureSide
from .contracts import Strategy
from .feature_engine460 import inspect_target_d1_atr
from .market_data import Timeframe
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .s1_context_preview439 import S1State439
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B5RiskPlan555:
    prior: B5VolumePlan554
    terms: B4RiskTerms542
    resistance_start: int
    resistance_index: int
    resistance_policy: B2PivotPolicy516


@dataclass(frozen=True)
class B5RiskIngredient555:
    state: RangeState385
    reason: str
    private_prior: B5VolumeIngredient554
    private_reference: Decimal | None = None
    private_stop: Decimal | None = None
    private_target: Decimal | None = None
    private_atr: Decimal | None = None
    private_net_risk: Decimal | None = None
    private_net_reward: Decimal | None = None
    private_net_rr: Decimal | None = None
    private_entry_factor: Decimal | None = None
    private_exit_factor: Decimal | None = None


class _ATR555(Protocol):
    def __call__(self, inputs: BaselineResolvedInputs, p: B4RiskTerms542,
                 target: CanonicalCandleV12) -> Decimal | None: ...


def _validate555(p: B5RiskPlan555) -> None:
    if type(p) is not B5RiskPlan555 or type(p.prior) is not B5VolumePlan554:
        raise ValueError("MST_555_EXACT_VOLUME_PRIOR")
    r = p.terms
    if type(r) is not B4RiskTerms542 or type(r.strategy) is not Strategy:
        raise ValueError("MST_555_EXPLICIT_STRATEGY_RISK")
    if type(r.policy_version) is not str or not r.policy_version.strip():
        raise ValueError("MST_555_EXPLICIT_POLICY")
    if type(r.known_at_utc) is not datetime or r.known_at_utc.utcoffset() != timedelta(0):
        raise ValueError("MST_555_POLICY_CLOCK")
    if any(type(i) is not int for i in (r.atr_start,r.atr_stop)):
        raise ValueError("MST_555_EXACT_ATR_INDICES")
    if not 0 <= r.atr_start < r.atr_stop <= 512 or r.atr_stop-r.atr_start < 15:
        raise ValueError("MST_555_BOUNDED_ATR_WINDOW")
    if p.prior.timeframe is Timeframe.D1 and r.atr_stop != p.prior.target_index:
        raise ValueError("MST_555_D1_PREFIX_BEFORE_TARGET")
    _rates542(r)
    _policy516(p.resistance_policy)
    if any(type(i) is not int for i in (p.resistance_start,p.resistance_index)):
        raise ValueError("MST_555_EXACT_RESISTANCE")
    if not 0 <= p.resistance_start <= p.resistance_index-p.resistance_policy.left_count:
        raise ValueError("MST_555_RESISTANCE_LEFT_WITNESS")
    if not p.resistance_index+p.resistance_policy.right_count < r.atr_stop:
        raise ValueError("MST_555_RESISTANCE_RIGHT_WITNESS")


def _net555(r: B4RiskTerms542, prior: B5VolumeIngredient554, ref: Decimal,
            stop: Decimal, resistance: Decimal, atr: Decimal) -> B5RiskIngredient555:
    with localcontext() as ctx:
        ctx.prec = 50
        ef = (1+r.buy_slippage_rate)*(1+r.buy_fee_rate)
        xf = (1-r.sell_slippage_rate)*(1-r.sell_fee_rate-r.sell_tax_rate)
        risk = ref*ef-stop*xf
        reward = resistance*xf-ref*ef
        if risk <= 0:
            return B5RiskIngredient555(RangeState385.BLOCKED,"RF_NONPOSITIVE_NET_RISK",prior)
        ratio = reward/risk
        threshold = r.candidate_min_net_rr
        if reward <= 0:
            state = RangeState385.NONMATCH
        elif threshold is None:
            state = RangeState385.DISTANCE
        else:
            state = RangeState385.MATCH if reward >= threshold*risk else RangeState385.NONMATCH
    return B5RiskIngredient555(state,"RF_NET_RISK_CANDIDATE_ONLY",prior,
        ref,stop,resistance,atr,risk,reward,ratio,ef,xf)


def _resistance555(inputs: BaselineResolvedInputs, p: B5RiskPlan555,
                   target: CanonicalCandleV12) -> tuple[Decimal | None,RangeState385]:
    rows,state = history516(rows516(inputs,Timeframe.D1),p.resistance_start,p.terms.atr_stop,target)
    if rows is None:
        return None,RangeState385.MISSING if state is S1State439.MISSING else RangeState385.BLOCKED
    cutoff = target.market_bar_key.bar_start_utc
    i = p.resistance_index-p.resistance_start
    witness,state = pivot516(rows,i,p.resistance_policy,StructureSide.HIGH,cutoff)
    if state is not S1State439.MATCH or witness.pivot_price is None:
        return None,RangeState385.BLOCKED if state is S1State439.BLOCKED else RangeState385.NONMATCH
    path = sequence516(rows,cutoff)
    if path is None:
        return None,RangeState385.BLOCKED
    level = witness.pivot_price
    if any(b.close > level for b in path[i+1:]):
        return None,RangeState385.NONMATCH
    return level,RangeState385.MATCH


def _shape555(r: B4RiskTerms542, prior: B5VolumeIngredient554,
              ref: Decimal, resistance: Decimal, atr: Decimal) -> B5RiskIngredient555:
    pivot = prior.private_prior.private_prior.private_pivot
    if pivot is None:
        return B5RiskIngredient555(RangeState385.BLOCKED,"RF_FORMER_PIVOT_MISSING",prior)
    with localcontext() as ctx:
        ctx.prec = 50
        stop = pivot-r.candidate_stop_buffer_atr*atr
    if not 0 < stop < ref < resistance:
        return B5RiskIngredient555(RangeState385.NONMATCH,"RF_INVALID_LONG_GEOMETRY",prior,
                                   ref,stop,resistance,atr)
    return _net555(r,prior,ref,stop,resistance,atr)


def _risk555(inputs: BaselineResolvedInputs, p: B5RiskPlan555, strategy: Strategy,
             prior: B5VolumeIngredient554) -> B5RiskIngredient555:
    if prior.state is not RangeState385.MATCH:
        return B5RiskIngredient555(RangeState385.BLOCKED,"RF_VOLUME_NOT_MATCHED",prior)
    v,r = p.prior,p.terms
    target = eligible516(rows516(inputs,v.timeframe)[v.target_index],inputs.as_of_utc)
    if target is None or target != prior.private_volume_bar or r.strategy is not strategy:
        return B5RiskIngredient555(RangeState385.BLOCKED,"RF_EXACT_VOLUME_SCOPE_UNRESOLVED",prior)
    if r.known_at_utc > target.market_bar_key.bar_start_utc:
        return B5RiskIngredient555(RangeState385.BLOCKED,"RF_RISK_POLICY_KNOWN_TOO_LATE",prior)
    atr = cast(_ATR555,inspect_target_d1_atr)(inputs,r,target)
    if atr is None or atr <= 0:
        return B5RiskIngredient555(RangeState385.BLOCKED,"RF_LATEST_D1_ATR_UNRESOLVED",prior)
    resistance,state = _resistance555(inputs,p,target)
    if resistance is None:
        return B5RiskIngredient555(state,"RF_CAUSAL_RESISTANCE_UNRESOLVED",prior)
    return _shape555(r,prior,target.close,resistance,atr)


def inspect_b5_risk555_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                               variant_id: str, plan: B5RiskPlan555) -> RangeEnginePreview385:
    _validate555(plan)
    preview = inspect_b5_volume554_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    route,prior = preview.assessments[-1]
    if type(prior) is not B5VolumeIngredient554:
        raise ValueError("MST_555_EXACT_VOLUME_PROOF")
    return RangeEnginePreview385(preview.assessments[:-1]+((route,_risk555(inputs,plan,strategy,prior)),))
