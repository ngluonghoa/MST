"""§523 B2 strategy-scoped hypothetical settlement; no fill."""
from dataclasses import dataclass
from typing import Callable, Protocol, cast

from .b2_context516 import B2Preview516
from .b2_session522 import B2SessionPlan522, B2SessionIngredient522, inspect_b2_session522_preview
from .b8_settlement427 import B8SettlementPlan427, B8SettlementResult427, inspect_settlement427, validate_settlement427
from .contracts import Strategy
from .private_multitf_readiness import BaselineResolvedInputs
from .s1_context_preview439 import S1State439
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B2SettlementPlan523:
    prior: B2SessionPlan522
    settlement: B8SettlementPlan427


@dataclass(frozen=True)
class B2SettlementIngredient523:
    state: S1State439
    reason: str
    private_prior: B2SessionIngredient522
    private_settlement: B8SettlementResult427 | None = None


class _Settlement523(Protocol):
    def __call__(self, target: CanonicalCandleV12, p: B8SettlementPlan427, *,
                 strategy: Strategy) -> B8SettlementResult427: ...


def _settlement523(p: B2SettlementPlan523, prior: B2SessionIngredient522,
                   strategy: Strategy) -> B2SettlementIngredient523:
    if prior.state is not S1State439.MATCH or prior.private_candidate is None:
        return B2SettlementIngredient523(S1State439.BLOCKED,"RAW_SESSION_NOT_MATCHED",prior)
    r = cast(_Settlement523,inspect_settlement427)(prior.private_candidate,p.settlement,strategy=strategy)
    if r.state == "BLOCKED":
        state = S1State439.BLOCKED
    else:
        state = S1State439.MATCH if r.candidate_match is True else S1State439.NONMATCH
    return B2SettlementIngredient523(state,r.reason,prior,r)


def inspect_b2_settlement523_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                     variant_id: str, plan: B2SettlementPlan523) -> B2Preview516:
    if type(plan) is not B2SettlementPlan523 or type(plan.prior) is not B2SessionPlan522:
        raise ValueError("MST_523_EXACT_SESSION_PLAN")
    cast(Callable[[B8SettlementPlan427],None],validate_settlement427)(plan.settlement)
    preview = inspect_b2_session522_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    route,prior = preview.assessments[-1]
    if type(prior) is not B2SessionIngredient522:
        raise ValueError("MST_523_EXACT_SESSION_PROOF")
    return B2Preview516(preview.assessments[:-1]+((route,_settlement523(plan,prior,strategy)),))
