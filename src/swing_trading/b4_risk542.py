"""§542 B4 structural net reward/risk candidate, no fill or action."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal, localcontext
from typing import Protocol, cast

from .b2_context516 import B2PivotPolicy516, eligible516, history516, pivot516, rows516, sequence516, _policy516
from .b4_confirm541 import B4ConfirmPlan541, B4ConfirmIngredient541, inspect_b4_confirm541_preview
from .causal_structure_geometry import StructureSide
from .contracts import Strategy
from .feature_engine460 import inspect_target_d1_atr
from .market_data import Timeframe
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .s1_context_preview439 import S1State439
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B4RiskTerms542:
    strategy: Strategy
    policy_version: str
    known_at_utc: datetime
    atr_start: int
    atr_stop: int
    candidate_stop_buffer_atr: Decimal
    buy_fee_rate: Decimal
    sell_fee_rate: Decimal
    sell_tax_rate: Decimal
    buy_slippage_rate: Decimal
    sell_slippage_rate: Decimal
    candidate_min_net_rr: Decimal | None


@dataclass(frozen=True)
class B4RiskPlan542:
    prior: B4ConfirmPlan541
    terms: B4RiskTerms542
    resistance_start: int
    resistance_index: int
    resistance_policy: B2PivotPolicy516


@dataclass(frozen=True)
class B4RiskIngredient542:
    state: RangeState385
    reason: str
    private_prior: B4ConfirmIngredient541
    private_reference: Decimal | None = None
    private_stop: Decimal | None = None
    private_target: Decimal | None = None
    private_atr: Decimal | None = None
    private_net_risk: Decimal | None = None
    private_net_reward: Decimal | None = None
    private_net_rr: Decimal | None = None
    private_entry_factor: Decimal | None = None
    private_exit_factor: Decimal | None = None


class _ATR542(Protocol):
    def __call__(self, inputs: BaselineResolvedInputs, p: B4RiskTerms542,
                 target: CanonicalCandleV12) -> Decimal | None: ...


def _nonnegative542(v: Decimal) -> bool:
    return type(v) is Decimal and v.is_finite() and v >= 0


def _rates542(r: B4RiskTerms542) -> None:
    rates = (r.buy_fee_rate,r.sell_fee_rate,r.sell_tax_rate,r.buy_slippage_rate,r.sell_slippage_rate)
    if any(not _nonnegative542(v) or v >= 1 for v in rates):
        raise ValueError("MST_542_EXPLICIT_COST_RATES")
    if r.sell_fee_rate+r.sell_tax_rate >= 1:
        raise ValueError("MST_542_EXIT_COST_RANGE")
    if not _nonnegative542(r.candidate_stop_buffer_atr):
        raise ValueError("MST_542_EXPLICIT_ATR_BUFFER")
    k = r.candidate_min_net_rr
    if k is not None and (not _nonnegative542(k) or k == 0):
        raise ValueError("MST_542_EXPLICIT_POSITIVE_RR")


def _validate542(p: B4RiskPlan542) -> None:
    if type(p) is not B4RiskPlan542 or type(p.prior) is not B4ConfirmPlan541:
        raise ValueError("MST_542_EXACT_PRIOR")
    r = p.terms
    if type(r) is not B4RiskTerms542 or type(r.strategy) is not Strategy:
        raise ValueError("MST_542_EXPLICIT_STRATEGY_TERMS")
    if type(r.policy_version) is not str or not r.policy_version.strip():
        raise ValueError("MST_542_EXPLICIT_POLICY")
    if type(r.known_at_utc) is not datetime or r.known_at_utc.utcoffset() != timedelta(0):
        raise ValueError("MST_542_POLICY_CLOCK")
    if any(type(i) is not int for i in (r.atr_start,r.atr_stop)):
        raise ValueError("MST_542_EXACT_ATR_INDICES")
    if not 0 <= r.atr_start < r.atr_stop == p.prior.d1_stop <= 512 or r.atr_stop-r.atr_start < 15:
        raise ValueError("MST_542_LATEST_ATR_WINDOW")
    _rates542(r)
    _policy516(p.resistance_policy)
    if any(type(i) is not int for i in (p.resistance_start,p.resistance_index)):
        raise ValueError("MST_542_EXACT_RESISTANCE_INDICES")
    if not 0 <= p.resistance_start <= p.resistance_index-p.resistance_policy.left_count:
        raise ValueError("MST_542_RESISTANCE_LEFT_WITNESS")
    if not p.resistance_index+p.resistance_policy.right_count < p.prior.d1_stop:
        raise ValueError("MST_542_RESISTANCE_RIGHT_WITNESS")


def _net542(r: B4RiskTerms542, prior: B4ConfirmIngredient541, reference: Decimal,
            stop: Decimal, target: Decimal, atr: Decimal) -> B4RiskIngredient542:
    with localcontext() as ctx:
        ctx.prec = 50
        entry_factor = (1+r.buy_slippage_rate)*(1+r.buy_fee_rate)
        exit_factor = (1-r.sell_slippage_rate)*(1-r.sell_fee_rate-r.sell_tax_rate)
        risk = reference*entry_factor-stop*exit_factor
        reward = target*exit_factor-reference*entry_factor
        if risk <= 0:
            return B4RiskIngredient542(RangeState385.BLOCKED,"RF_NONPOSITIVE_NET_RISK",prior)
        ratio = reward/risk
        k = r.candidate_min_net_rr
        if reward <= 0:
            state = RangeState385.NONMATCH
        elif k is None:
            state = RangeState385.DISTANCE
        else:
            state = RangeState385.MATCH if reward >= k*risk else RangeState385.NONMATCH
    return B4RiskIngredient542(state,"RF_STRUCTURAL_NET_RR_CANDIDATE_ONLY",prior,
        reference,stop,target,atr,risk,reward,ratio,entry_factor,exit_factor)


def _resistance542(inputs: BaselineResolvedInputs, p: B4RiskPlan542,
                   target: CanonicalCandleV12) -> tuple[Decimal | None, RangeState385]:
    rows, state = history516(rows516(inputs,Timeframe.D1),p.resistance_start,p.prior.d1_stop,target)
    if rows is None:
        return None, RangeState385.MISSING if state is S1State439.MISSING else RangeState385.BLOCKED
    cutoff = target.market_bar_key.bar_start_utc
    index = p.resistance_index-p.resistance_start
    pivot,state = pivot516(rows,index,p.resistance_policy,StructureSide.HIGH,cutoff)
    if state is not S1State439.MATCH or pivot.pivot_price is None:
        return None, RangeState385.BLOCKED if state is S1State439.BLOCKED else RangeState385.NONMATCH
    bars = sequence516(rows,cutoff)
    if bars is None:
        return None, RangeState385.BLOCKED
    level = pivot.pivot_price
    if any(b.close > level for b in bars[index+1:]):
        return None, RangeState385.NONMATCH
    return level, RangeState385.MATCH


def _shape542(r: B4RiskTerms542, prior: B4ConfirmIngredient541,
              reference: Decimal, target: Decimal, atr: Decimal) -> B4RiskIngredient542:
    support = prior.private_prior.private_hl
    if support is None:
        return B4RiskIngredient542(RangeState385.BLOCKED,"RF_CONFIRMED_HL_MISSING",prior)
    with localcontext() as ctx:
        ctx.prec = 50
        stop = support-r.candidate_stop_buffer_atr*atr
    if not 0 < stop < reference < target:
        return B4RiskIngredient542(RangeState385.NONMATCH,"RF_INVALID_LONG_GEOMETRY",prior,
                                   reference,stop,target,atr)
    return _net542(r,prior,reference,stop,target,atr)


def _risk542(inputs: BaselineResolvedInputs, p: B4RiskPlan542, strategy: Strategy,
             prior: B4ConfirmIngredient541) -> B4RiskIngredient542:
    if prior.state is not RangeState385.MATCH:
        return B4RiskIngredient542(RangeState385.BLOCKED,"B4_RF_GEOMETRY_NOT_MATCHED",prior)
    g,r = p.prior,p.terms
    target = eligible516(rows516(inputs,g.timeframe)[g.target_index],inputs.as_of_utc)
    if target is None or r.strategy is not strategy:
        return B4RiskIngredient542(RangeState385.BLOCKED,"RF_SCOPE_UNRESOLVED",prior)
    if r.known_at_utc > target.market_bar_key.bar_start_utc:
        return B4RiskIngredient542(RangeState385.BLOCKED,"RF_POLICY_NOT_CAUSALLY_KNOWN",prior)
    atr = cast(_ATR542,inspect_target_d1_atr)(inputs,r,target)
    if atr is None or atr <= 0:
        return B4RiskIngredient542(RangeState385.BLOCKED,"RF_LATEST_D1_ATR_UNRESOLVED",prior)
    resistance,state = _resistance542(inputs,p,target)
    if resistance is None:
        return B4RiskIngredient542(state,"RF_CAUSAL_RESISTANCE_UNRESOLVED",prior)
    return _shape542(r,prior,target.close,resistance,atr)


def inspect_b4_risk542_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                               variant_id: str, plan: B4RiskPlan542) -> RangeEnginePreview385:
    _validate542(plan)
    preview = inspect_b4_confirm541_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    route,prior = preview.assessments[-1]
    if type(prior) is not B4ConfirmIngredient541:
        raise ValueError("MST_542_EXACT_RF_PROOF")
    return RangeEnginePreview385(preview.assessments[:-1]+((route,_risk542(inputs,plan,strategy,prior)),))
