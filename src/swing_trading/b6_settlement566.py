"""§566 B6 strategy-scoped hypothetical settlement; no fill."""
from dataclasses import dataclass
from typing import Callable, Protocol, cast

from .b6_session565 import B6SessionPlan565, B6SessionIngredient565, inspect_b6_session565_preview
from .b8_settlement427 import B8SettlementPlan427, B8SettlementResult427, inspect_settlement427, validate_settlement427
from .contracts import Strategy
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B6SettlementPlan566:
    prior: B6SessionPlan565
    settlement: B8SettlementPlan427


@dataclass(frozen=True)
class B6SettlementIngredient566:
    state: RangeState385
    reason: str
    private_prior: B6SessionIngredient565
    private_settlement: B8SettlementResult427 | None = None


class _Settlement566(Protocol):
    def __call__(self, target: CanonicalCandleV12, p: B8SettlementPlan427, *,
                 strategy: Strategy) -> B8SettlementResult427: ...


def _settlement566(p: B6SettlementPlan566, prior: B6SessionIngredient565,
                   strategy: Strategy) -> B6SettlementIngredient566:
    if prior.state is not RangeState385.MATCH or prior.private_candidate is None:
        return B6SettlementIngredient566(RangeState385.BLOCKED,"RAW_SESSION_NOT_MATCHED",prior)
    r = cast(_Settlement566,inspect_settlement427)(prior.private_candidate,p.settlement,strategy=strategy)
    if r.state == "BLOCKED":
        state = RangeState385.BLOCKED
    else:
        state = RangeState385.MATCH if r.candidate_match is True else RangeState385.NONMATCH
    return B6SettlementIngredient566(state,r.reason,prior,r)


def inspect_b6_settlement566_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                     variant_id: str, plan: B6SettlementPlan566) -> RangeEnginePreview385:
    if type(plan) is not B6SettlementPlan566 or type(plan.prior) is not B6SessionPlan565:
        raise ValueError("MST_566_EXACT_SESSION_PLAN")
    cast(Callable[[B8SettlementPlan427],None],validate_settlement427)(plan.settlement)
    preview = inspect_b6_session565_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    route,prior = preview.assessments[-1]
    if type(prior) is not B6SessionIngredient565:
        raise ValueError("MST_566_EXACT_SESSION_PROOF")
    return RangeEnginePreview385(preview.assessments[:-1]+((route,_settlement566(plan,prior,strategy)),))
