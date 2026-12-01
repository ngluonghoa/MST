"""§558 B5 strategy-scoped hypothetical settlement; no fill."""
from dataclasses import dataclass
from typing import Callable, Protocol, cast

from .b5_session557 import B5SessionPlan557, B5SessionIngredient557, inspect_b5_session557_preview
from .b8_settlement427 import B8SettlementPlan427, B8SettlementResult427, inspect_settlement427, validate_settlement427
from .contracts import Strategy
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B5SettlementPlan558:
    prior: B5SessionPlan557
    settlement: B8SettlementPlan427


@dataclass(frozen=True)
class B5SettlementIngredient558:
    state: RangeState385
    reason: str
    private_prior: B5SessionIngredient557
    private_settlement: B8SettlementResult427 | None = None


class _Settlement558(Protocol):
    def __call__(self, target: CanonicalCandleV12, p: B8SettlementPlan427, *,
                 strategy: Strategy) -> B8SettlementResult427: ...


def _settlement558(p: B5SettlementPlan558, prior: B5SessionIngredient557,
                   strategy: Strategy) -> B5SettlementIngredient558:
    if prior.state is not RangeState385.MATCH or prior.private_candidate is None:
        return B5SettlementIngredient558(RangeState385.BLOCKED,"RAW_SESSION_NOT_MATCHED",prior)
    r = cast(_Settlement558,inspect_settlement427)(prior.private_candidate,p.settlement,strategy=strategy)
    if r.state == "BLOCKED":
        state = RangeState385.BLOCKED
    else:
        state = RangeState385.MATCH if r.candidate_match is True else RangeState385.NONMATCH
    return B5SettlementIngredient558(state,r.reason,prior,r)


def inspect_b5_settlement558_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                     variant_id: str, plan: B5SettlementPlan558) -> RangeEnginePreview385:
    if type(plan) is not B5SettlementPlan558 or type(plan.prior) is not B5SessionPlan557:
        raise ValueError("MST_558_EXACT_SESSION_PLAN")
    cast(Callable[[B8SettlementPlan427],None],validate_settlement427)(plan.settlement)
    preview = inspect_b5_session557_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    route,prior = preview.assessments[-1]
    if type(prior) is not B5SessionIngredient557:
        raise ValueError("MST_558_EXACT_SESSION_PROOF")
    return RangeEnginePreview385(preview.assessments[:-1]+((route,_settlement558(plan,prior,strategy)),))
