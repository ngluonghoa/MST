"""§543 B4 no-chase and cost-adjusted max-entry candidate."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_FLOOR, localcontext

from .b2_context516 import eligible516, rows516
from .b4_risk542 import B4RiskPlan542, B4RiskIngredient542, _nonnegative542, inspect_b4_risk542_preview
from .contracts import Strategy
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385


@dataclass(frozen=True)
class B4EntryTerms543:
    policy_version: str
    known_at_utc: datetime
    candidate_max_extension_atr: Decimal | None


@dataclass(frozen=True)
class B4EntryPlan543:
    prior: B4RiskPlan542
    terms: B4EntryTerms543


@dataclass(frozen=True)
class B4EntryIngredient543:
    state: RangeState385
    reason: str
    private_prior: B4RiskIngredient542
    private_pivot: Decimal | None = None
    private_no_chase_cap: Decimal | None = None
    private_rr_cap: Decimal | None = None
    private_max_entry: Decimal | None = None


def _validate543(p: B4EntryPlan543) -> None:
    if type(p) is not B4EntryPlan543 or type(p.prior) is not B4RiskPlan542:
        raise ValueError("MST_543_EXACT_PRIOR")
    e = p.terms
    if type(e) is not B4EntryTerms543 or type(e.policy_version) is not str or not e.policy_version.strip():
        raise ValueError("MST_543_EXPLICIT_POLICY")
    if type(e.known_at_utc) is not datetime or e.known_at_utc.utcoffset() != timedelta(0):
        raise ValueError("MST_543_POLICY_CLOCK")
    k = e.candidate_max_extension_atr
    if k is not None and not _nonnegative542(k):
        raise ValueError("MST_543_EXPLICIT_EXTENSION")


def _caps543(p: B4EntryPlan543, risk: B4RiskIngredient542) -> B4EntryIngredient543:
    ref,stop,target,atr = risk.private_reference,risk.private_stop,risk.private_target,risk.private_atr
    pivot,ef,xf = risk.private_prior.private_pivot,risk.private_entry_factor,risk.private_exit_factor
    k,ext = p.prior.terms.candidate_min_net_rr,p.terms.candidate_max_extension_atr
    if ref is None or stop is None or target is None or atr is None or pivot is None:
        return B4EntryIngredient543(RangeState385.BLOCKED,"RF_RISK_GEOMETRY_MISSING",risk)
    if ef is None or xf is None or k is None or ef <= 0 or xf <= 0 or k <= 0 or atr <= 0:
        return B4EntryIngredient543(RangeState385.BLOCKED,"RF_COST_OR_RR_MISSING",risk)
    if ext is None:
        return B4EntryIngredient543(RangeState385.DISTANCE,"RF_EXTENSION_NOT_SUPPLIED",risk)
    with localcontext() as ctx:
        ctx.prec = 50
        ctx.rounding = ROUND_FLOOR
        chase = pivot+ext*atr
        rr = (target+k*stop)*xf/((1+k)*ef)
        cap = min(chase,rr)
    state = RangeState385.MATCH if pivot < ref <= cap else RangeState385.NONMATCH
    return B4EntryIngredient543(state,"RF_MAX_ENTRY_CANDIDATE_ONLY",risk,pivot,chase,rr,cap)


def _entry543(inputs: BaselineResolvedInputs, p: B4EntryPlan543,
              risk: B4RiskIngredient542) -> B4EntryIngredient543:
    if risk.state is not RangeState385.MATCH:
        return B4EntryIngredient543(RangeState385.BLOCKED,"RF_RISK_NOT_MATCHED",risk)
    g = p.prior.prior
    target = eligible516(rows516(inputs,g.timeframe)[g.target_index],inputs.as_of_utc)
    if target is None or p.terms.known_at_utc > target.market_bar_key.bar_start_utc:
        return B4EntryIngredient543(RangeState385.BLOCKED,"RF_ENTRY_POLICY_OR_TARGET_NOT_CAUSAL",risk)
    return _caps543(p,risk)


def inspect_b4_entry543_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                variant_id: str, plan: B4EntryPlan543) -> RangeEnginePreview385:
    _validate543(plan)
    preview = inspect_b4_risk542_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    route,risk = preview.assessments[-1]
    if type(risk) is not B4RiskIngredient542:
        raise ValueError("MST_543_EXACT_RISK_PROOF")
    return RangeEnginePreview385(preview.assessments[:-1]+((route,_entry543(inputs,plan,risk)),))
