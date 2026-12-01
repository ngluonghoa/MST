"""§556 B5 explicit cost-adjusted maximum entry and no-chase candidate."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_FLOOR, localcontext

from .b4_entry543 import B4EntryTerms543
from .b4_risk542 import _nonnegative542
from .b5_risk555 import B5RiskPlan555, B5RiskIngredient555, inspect_b5_risk555_preview
from .contracts import Strategy
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385


@dataclass(frozen=True)
class B5EntryPlan556:
    prior: B5RiskPlan555
    terms: B4EntryTerms543


@dataclass(frozen=True)
class B5EntryIngredient556:
    state: RangeState385
    reason: str
    private_prior: B5RiskIngredient555
    private_pivot: Decimal | None = None
    private_no_chase_cap: Decimal | None = None
    private_rr_cap: Decimal | None = None
    private_max_entry: Decimal | None = None


def _validate556(p: B5EntryPlan556) -> None:
    if type(p) is not B5EntryPlan556 or type(p.prior) is not B5RiskPlan555:
        raise ValueError("MST_556_EXACT_RISK")
    e = p.terms
    if type(e) is not B4EntryTerms543 or type(e.policy_version) is not str or not e.policy_version.strip():
        raise ValueError("MST_556_EXPLICIT_POLICY")
    if type(e.known_at_utc) is not datetime or e.known_at_utc.utcoffset() != timedelta(0):
        raise ValueError("MST_556_POLICY_CLOCK")
    k = e.candidate_max_extension_atr
    if k is not None and not _nonnegative542(k):
        raise ValueError("MST_556_EXPLICIT_EXTENSION")


def _caps556(p: B5EntryPlan556, risk: B5RiskIngredient555) -> B5EntryIngredient556:
    ref,stop,target,atr = risk.private_reference,risk.private_stop,risk.private_target,risk.private_atr
    pivot = risk.private_prior.private_prior.private_pivot
    ef,xf = risk.private_entry_factor,risk.private_exit_factor
    k,ext = p.prior.terms.candidate_min_net_rr,p.terms.candidate_max_extension_atr
    if ref is None or stop is None or target is None or atr is None or pivot is None:
        return B5EntryIngredient556(RangeState385.BLOCKED,"RF_RISK_GEOMETRY_MISSING",risk)
    if ef is None or xf is None or k is None or ef <= 0 or xf <= 0 or k <= 0 or atr <= 0:
        return B5EntryIngredient556(RangeState385.BLOCKED,"RF_COST_OR_RR_MISSING",risk)
    if ext is None:
        return B5EntryIngredient556(RangeState385.DISTANCE,"RF_EXTENSION_NOT_SUPPLIED",risk)
    with localcontext() as ctx:
        ctx.prec = 50
        ctx.rounding = ROUND_FLOOR
        chase = pivot+ext*atr
        rr = (target+k*stop)*xf/((1+k)*ef)
        cap = min(chase,rr)
    state = RangeState385.MATCH if pivot < ref <= cap else RangeState385.NONMATCH
    return B5EntryIngredient556(state,"RF_MAX_ENTRY_CANDIDATE_ONLY",risk,pivot,chase,rr,cap)


def _entry556(p: B5EntryPlan556, risk: B5RiskIngredient555) -> B5EntryIngredient556:
    if risk.state is not RangeState385.MATCH:
        return B5EntryIngredient556(RangeState385.BLOCKED,"RF_RISK_NOT_MATCHED",risk)
    bar = risk.private_prior.private_volume_bar
    if bar is None or bar.close != risk.private_reference or p.terms.known_at_utc > bar.market_bar_key.bar_start_utc:
        return B5EntryIngredient556(RangeState385.BLOCKED,"RF_ENTRY_POLICY_OR_REFERENCE_NOT_CAUSAL",risk)
    return _caps556(p,risk)


def inspect_b5_entry556_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                variant_id: str, plan: B5EntryPlan556) -> RangeEnginePreview385:
    _validate556(plan)
    preview = inspect_b5_risk555_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    route,risk = preview.assessments[-1]
    if type(risk) is not B5RiskIngredient555:
        raise ValueError("MST_556_EXACT_RISK_PROOF")
    return RangeEnginePreview385(preview.assessments[:-1]+((route,_entry556(plan,risk)),))
