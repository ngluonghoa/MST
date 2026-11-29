"""§520 B2 structural net reward/risk candidate, no fill or action."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal, localcontext
from typing import Protocol, cast

from .b2_context516 import B2Preview516, eligible516, rows516
from .b2_confirm519 import B2ConfirmPlan519, B2ConfirmIngredient519, inspect_b2_confirm519_preview
from .contracts import Strategy
from .feature_engine460 import inspect_target_d1_atr
from .private_multitf_readiness import BaselineResolvedInputs
from .s1_context_preview439 import S1State439
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B2RiskTerms520:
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
class B2RiskPlan520:
    prior: B2ConfirmPlan519
    terms: B2RiskTerms520


@dataclass(frozen=True)
class B2RiskIngredient520:
    state: S1State439
    reason: str
    private_prior: B2ConfirmIngredient519
    private_reference: Decimal | None = None
    private_stop: Decimal | None = None
    private_target: Decimal | None = None
    private_atr: Decimal | None = None
    private_net_risk: Decimal | None = None
    private_net_reward: Decimal | None = None
    private_net_rr: Decimal | None = None
    private_entry_factor: Decimal | None = None
    private_exit_factor: Decimal | None = None


class _ATR520(Protocol):
    def __call__(self, inputs: BaselineResolvedInputs, p: B2RiskTerms520,
                 target: CanonicalCandleV12) -> Decimal | None: ...


def _nonnegative520(v: Decimal) -> bool:
    return type(v) is Decimal and v.is_finite() and v >= 0


def _rates520(r: B2RiskTerms520) -> None:
    rates = (r.buy_fee_rate,r.sell_fee_rate,r.sell_tax_rate,r.buy_slippage_rate,r.sell_slippage_rate)
    if any(not _nonnegative520(v) or v >= 1 for v in rates):
        raise ValueError("MST_520_EXPLICIT_COST_RATES")
    if r.sell_fee_rate+r.sell_tax_rate >= 1:
        raise ValueError("MST_520_EXIT_COST_RANGE")
    if not _nonnegative520(r.candidate_stop_buffer_atr):
        raise ValueError("MST_520_EXPLICIT_ATR_BUFFER")
    k = r.candidate_min_net_rr
    if k is not None and (not _nonnegative520(k) or k == 0):
        raise ValueError("MST_520_EXPLICIT_POSITIVE_RR")


def _validate520(p: B2RiskPlan520) -> None:
    if type(p) is not B2RiskPlan520 or type(p.prior) is not B2ConfirmPlan519:
        raise ValueError("MST_520_EXACT_PRIOR")
    r = p.terms
    if type(r) is not B2RiskTerms520 or type(r.strategy) is not Strategy:
        raise ValueError("MST_520_EXPLICIT_STRATEGY_TERMS")
    if type(r.policy_version) is not str or not r.policy_version.strip():
        raise ValueError("MST_520_EXPLICIT_POLICY")
    if type(r.known_at_utc) is not datetime or r.known_at_utc.utcoffset() != timedelta(0):
        raise ValueError("MST_520_POLICY_CLOCK")
    if any(type(i) is not int for i in (r.atr_start,r.atr_stop)):
        raise ValueError("MST_520_EXACT_ATR_INDICES")
    if not 0 <= r.atr_start < r.atr_stop == p.prior.d1_stop <= 512 or r.atr_stop-r.atr_start < 15:
        raise ValueError("MST_520_LATEST_ATR_WINDOW")
    _rates520(r)


def _net520(r: B2RiskTerms520, prior: B2ConfirmIngredient519, reference: Decimal,
            stop: Decimal, target: Decimal, atr: Decimal) -> B2RiskIngredient520:
    with localcontext() as ctx:
        ctx.prec = 50
        entry_factor = (1+r.buy_slippage_rate)*(1+r.buy_fee_rate)
        exit_factor = (1-r.sell_slippage_rate)*(1-r.sell_fee_rate-r.sell_tax_rate)
        risk = reference*entry_factor-stop*exit_factor
        reward = target*exit_factor-reference*entry_factor
        if risk <= 0:
            return B2RiskIngredient520(S1State439.BLOCKED,"RF_NONPOSITIVE_NET_RISK",prior)
        ratio = reward/risk
        k = r.candidate_min_net_rr
        if reward <= 0:
            state = S1State439.NONMATCH
        elif k is None:
            state = S1State439.DISTANCE
        else:
            state = S1State439.MATCH if reward >= k*risk else S1State439.NONMATCH
    return B2RiskIngredient520(state,"RF_STRUCTURAL_NET_RR_CANDIDATE_ONLY",prior,
        reference,stop,target,atr,risk,reward,ratio,entry_factor,exit_factor)


def _shape520(r: B2RiskTerms520, prior: B2ConfirmIngredient519,
              reference: Decimal, atr: Decimal) -> B2RiskIngredient520:
    context = prior.private_prior.private_prior.private_context
    support,target = context.private_support,context.private_d1_hh
    if support is None or target is None:
        return B2RiskIngredient520(S1State439.BLOCKED,"RF_STRUCTURAL_LEVELS_MISSING",prior)
    with localcontext() as ctx:
        ctx.prec = 50
        stop = support-r.candidate_stop_buffer_atr*atr
    if not 0 < stop < reference < target:
        return B2RiskIngredient520(S1State439.NONMATCH,"RF_INVALID_LONG_GEOMETRY",prior,
                                   reference,stop,target,atr)
    return _net520(r,prior,reference,stop,target,atr)


def _risk520(inputs: BaselineResolvedInputs, p: B2RiskPlan520, strategy: Strategy,
             prior: B2ConfirmIngredient519) -> B2RiskIngredient520:
    if prior.state is not S1State439.MATCH:
        return B2RiskIngredient520(S1State439.BLOCKED,"B2_RF_GEOMETRY_NOT_MATCHED",prior)
    g,r = p.prior,p.terms
    target = eligible516(rows516(inputs,g.timeframe)[g.target_index],inputs.as_of_utc)
    if target is None or r.strategy is not strategy:
        return B2RiskIngredient520(S1State439.BLOCKED,"RF_SCOPE_UNRESOLVED",prior)
    if r.known_at_utc > target.market_bar_key.bar_start_utc:
        return B2RiskIngredient520(S1State439.BLOCKED,"RF_POLICY_NOT_CAUSALLY_KNOWN",prior)
    atr = cast(_ATR520,inspect_target_d1_atr)(inputs,r,target)
    if atr is None or atr <= 0:
        return B2RiskIngredient520(S1State439.BLOCKED,"RF_LATEST_D1_ATR_UNRESOLVED",prior)
    return _shape520(r,prior,target.close,atr)


def inspect_b2_risk520_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                               variant_id: str, plan: B2RiskPlan520) -> B2Preview516:
    _validate520(plan)
    preview = inspect_b2_confirm519_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    route,prior = preview.assessments[-1]
    if type(prior) is not B2ConfirmIngredient519:
        raise ValueError("MST_520_EXACT_RF_PROOF")
    return B2Preview516(preview.assessments[:-1]+((route,_risk520(inputs,plan,strategy,prior)),))
