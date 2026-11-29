"""§532 B3 no-chase and cost-adjusted max-entry candidate."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_FLOOR, localcontext

from .b2_context516 import eligible516, rows516
from .b3_risk531 import B3RiskPlan531, B3RiskIngredient531, _nonnegative531, inspect_b3_risk531_preview
from .contracts import Strategy
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385


@dataclass(frozen=True)
class B3EntryTerms532:
    policy_version: str
    known_at_utc: datetime
    candidate_max_extension_atr: Decimal | None


@dataclass(frozen=True)
class B3EntryPlan532:
    prior: B3RiskPlan531
    terms: B3EntryTerms532


@dataclass(frozen=True)
class B3EntryIngredient532:
    state: RangeState385
    reason: str
    private_prior: B3RiskIngredient531
    private_pivot: Decimal | None = None
    private_no_chase_cap: Decimal | None = None
    private_rr_cap: Decimal | None = None
    private_max_entry: Decimal | None = None


def _validate532(p: B3EntryPlan532) -> None:
    if type(p) is not B3EntryPlan532 or type(p.prior) is not B3RiskPlan531:
        raise ValueError("MST_532_EXACT_PRIOR")
    e = p.terms
    if type(e) is not B3EntryTerms532 or type(e.policy_version) is not str or not e.policy_version.strip():
        raise ValueError("MST_532_EXPLICIT_POLICY")
    if type(e.known_at_utc) is not datetime or e.known_at_utc.utcoffset() != timedelta(0):
        raise ValueError("MST_532_POLICY_CLOCK")
    k = e.candidate_max_extension_atr
    if k is not None and not _nonnegative531(k):
        raise ValueError("MST_532_EXPLICIT_EXTENSION")


def _caps532(p: B3EntryPlan532, risk: B3RiskIngredient531) -> B3EntryIngredient532:
    ref,stop,target,atr = risk.private_reference,risk.private_stop,risk.private_target,risk.private_atr
    pivot,ef,xf = risk.private_prior.private_pivot,risk.private_entry_factor,risk.private_exit_factor
    k,ext = p.prior.terms.candidate_min_net_rr,p.terms.candidate_max_extension_atr
    if ref is None or stop is None or target is None or atr is None or pivot is None:
        return B3EntryIngredient532(RangeState385.BLOCKED,"RF_RISK_GEOMETRY_MISSING",risk)
    if ef is None or xf is None or k is None or ef <= 0 or xf <= 0 or k <= 0 or atr <= 0:
        return B3EntryIngredient532(RangeState385.BLOCKED,"RF_COST_OR_RR_MISSING",risk)
    if ext is None:
        return B3EntryIngredient532(RangeState385.DISTANCE,"RF_EXTENSION_NOT_SUPPLIED",risk)
    with localcontext() as ctx:
        ctx.prec = 50
        ctx.rounding = ROUND_FLOOR
        chase = pivot+ext*atr
        rr = (target+k*stop)*xf/((1+k)*ef)
        cap = min(chase,rr)
    state = RangeState385.MATCH if pivot < ref <= cap else RangeState385.NONMATCH
    return B3EntryIngredient532(state,"RF_MAX_ENTRY_CANDIDATE_ONLY",risk,pivot,chase,rr,cap)


def _entry532(inputs: BaselineResolvedInputs, p: B3EntryPlan532,
              risk: B3RiskIngredient531) -> B3EntryIngredient532:
    if risk.state is not RangeState385.MATCH:
        return B3EntryIngredient532(RangeState385.BLOCKED,"RF_RISK_NOT_MATCHED",risk)
    g = p.prior.prior
    target = eligible516(rows516(inputs,g.timeframe)[g.target_index],inputs.as_of_utc)
    if target is None or p.terms.known_at_utc > target.market_bar_key.bar_start_utc:
        return B3EntryIngredient532(RangeState385.BLOCKED,"RF_ENTRY_POLICY_OR_TARGET_NOT_CAUSAL",risk)
    return _caps532(p,risk)


def inspect_b3_entry532_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                variant_id: str, plan: B3EntryPlan532) -> RangeEnginePreview385:
    _validate532(plan)
    preview = inspect_b3_risk531_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    route,risk = preview.assessments[-1]
    if type(risk) is not B3RiskIngredient531:
        raise ValueError("MST_532_EXACT_RISK_PROOF")
    return RangeEnginePreview385(preview.assessments[:-1]+((route,_entry532(inputs,plan,risk)),))
