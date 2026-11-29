"""§521 B2 no-chase and cost-adjusted max-entry candidate."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_FLOOR, localcontext

from .b2_context516 import B2Preview516, eligible516, rows516
from .b2_risk520 import B2RiskPlan520, B2RiskIngredient520, _nonnegative520, inspect_b2_risk520_preview
from .contracts import Strategy
from .private_multitf_readiness import BaselineResolvedInputs
from .s1_context_preview439 import S1State439


@dataclass(frozen=True)
class B2EntryTerms521:
    policy_version: str
    known_at_utc: datetime
    candidate_max_extension_atr: Decimal | None


@dataclass(frozen=True)
class B2EntryPlan521:
    prior: B2RiskPlan520
    terms: B2EntryTerms521


@dataclass(frozen=True)
class B2EntryIngredient521:
    state: S1State439
    reason: str
    private_prior: B2RiskIngredient520
    private_pivot: Decimal | None = None
    private_no_chase_cap: Decimal | None = None
    private_rr_cap: Decimal | None = None
    private_max_entry: Decimal | None = None


def _validate521(p: B2EntryPlan521) -> None:
    if type(p) is not B2EntryPlan521 or type(p.prior) is not B2RiskPlan520:
        raise ValueError("MST_521_EXACT_PRIOR")
    e = p.terms
    if type(e) is not B2EntryTerms521 or type(e.policy_version) is not str or not e.policy_version.strip():
        raise ValueError("MST_521_EXPLICIT_POLICY")
    if type(e.known_at_utc) is not datetime or e.known_at_utc.utcoffset() != timedelta(0):
        raise ValueError("MST_521_POLICY_CLOCK")
    k = e.candidate_max_extension_atr
    if k is not None and not _nonnegative520(k):
        raise ValueError("MST_521_EXPLICIT_EXTENSION")


def _caps521(p: B2EntryPlan521, risk: B2RiskIngredient520) -> B2EntryIngredient521:
    ref,stop,target,atr = risk.private_reference,risk.private_stop,risk.private_target,risk.private_atr
    pivot,ef,xf = risk.private_prior.private_pivot,risk.private_entry_factor,risk.private_exit_factor
    k,ext = p.prior.terms.candidate_min_net_rr,p.terms.candidate_max_extension_atr
    if ref is None or stop is None or target is None or atr is None or pivot is None:
        return B2EntryIngredient521(S1State439.BLOCKED,"RF_RISK_GEOMETRY_MISSING",risk)
    if ef is None or xf is None or k is None or ef <= 0 or xf <= 0 or k <= 0 or atr <= 0:
        return B2EntryIngredient521(S1State439.BLOCKED,"RF_COST_OR_RR_MISSING",risk)
    if ext is None:
        return B2EntryIngredient521(S1State439.DISTANCE,"RF_EXTENSION_NOT_SUPPLIED",risk)
    with localcontext() as ctx:
        ctx.prec = 50
        ctx.rounding = ROUND_FLOOR
        chase = pivot+ext*atr
        rr = (target+k*stop)*xf/((1+k)*ef)
        cap = min(chase,rr)
    state = S1State439.MATCH if pivot < ref <= cap else S1State439.NONMATCH
    return B2EntryIngredient521(state,"RF_MAX_ENTRY_CANDIDATE_ONLY",risk,pivot,chase,rr,cap)


def _entry521(inputs: BaselineResolvedInputs, p: B2EntryPlan521,
              risk: B2RiskIngredient520) -> B2EntryIngredient521:
    if risk.state is not S1State439.MATCH:
        return B2EntryIngredient521(S1State439.BLOCKED,"RF_RISK_NOT_MATCHED",risk)
    g = p.prior.prior
    target = eligible516(rows516(inputs,g.timeframe)[g.target_index],inputs.as_of_utc)
    if target is None or p.terms.known_at_utc > target.market_bar_key.bar_start_utc:
        return B2EntryIngredient521(S1State439.BLOCKED,"RF_ENTRY_POLICY_OR_TARGET_NOT_CAUSAL",risk)
    return _caps521(p,risk)


def inspect_b2_entry521_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                variant_id: str, plan: B2EntryPlan521) -> B2Preview516:
    _validate521(plan)
    preview = inspect_b2_risk520_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    route,risk = preview.assessments[-1]
    if type(risk) is not B2RiskIngredient520:
        raise ValueError("MST_521_EXACT_RISK_PROOF")
    return B2Preview516(preview.assessments[:-1]+((route,_entry521(inputs,plan,risk)),))
