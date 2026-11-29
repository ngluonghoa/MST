"""§512 hypothetical settlement after B1 later raw session; no fill."""
from dataclasses import dataclass

from .b1_decline499 import B1Preview499
from .b1_session511 import B1SessionPlan511,inspect_b1_session511_preview
from .b8_settlement427 import B8SettlementPlan427,inspect_settlement427,validate_settlement427
from .s1_context_preview439 import S1State439


@dataclass(frozen=True)
class B1SettlementPlan512:
    prior: B1SessionPlan511
    settlement: B8SettlementPlan427


@dataclass(frozen=True)
class B1SettlementIngredient512:
    state: S1State439
    reason: str
    private_prior: object
    private_settlement: object


def _settlement512(rf,p,strategy):
    result=inspect_settlement427(rf.private_candidate,p.settlement,strategy=strategy)
    if result.state=="BLOCKED":
        state=S1State439.BLOCKED
    else:
        state=S1State439.MATCH if result.candidate_match is True else S1State439.NONMATCH
    return B1SettlementIngredient512(state,result.reason,rf,result)


def inspect_b1_settlement512_preview(inputs,*,strategy,variant_id,plan):
    if type(plan) is not B1SettlementPlan512 or type(plan.prior) is not B1SessionPlan511:
        raise ValueError("MST_512_EXACT_PRIOR")
    validate_settlement427(plan.settlement)
    preview=inspect_b1_session511_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    a=preview.assessments
    if len(a)!=4 or any(p.state is not S1State439.MATCH for _,p in a):
        return preview
    route,rf=a[-1]
    return B1Preview499(a[:-1]+((route,_settlement512(rf,plan,strategy)),))
