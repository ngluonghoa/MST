"""§545 B4 strategy-scoped hypothetical settlement; no fill."""
from dataclasses import dataclass
from typing import Callable, Protocol, cast

from .b4_session544 import B4SessionPlan544, B4SessionIngredient544, inspect_b4_session544_preview
from .b8_settlement427 import B8SettlementPlan427, B8SettlementResult427, inspect_settlement427, validate_settlement427
from .contracts import Strategy
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B4SettlementPlan545:
    prior: B4SessionPlan544
    settlement: B8SettlementPlan427


@dataclass(frozen=True)
class B4SettlementIngredient545:
    state: RangeState385
    reason: str
    private_prior: B4SessionIngredient544
    private_settlement: B8SettlementResult427 | None = None


class _Settlement545(Protocol):
    def __call__(self, target: CanonicalCandleV12, p: B8SettlementPlan427, *,
                 strategy: Strategy) -> B8SettlementResult427: ...


def _settlement545(p: B4SettlementPlan545, prior: B4SessionIngredient544,
                   strategy: Strategy) -> B4SettlementIngredient545:
    if prior.state is not RangeState385.MATCH or prior.private_candidate is None:
        return B4SettlementIngredient545(RangeState385.BLOCKED,"RAW_SESSION_NOT_MATCHED",prior)
    r = cast(_Settlement545,inspect_settlement427)(prior.private_candidate,p.settlement,strategy=strategy)
    if r.state == "BLOCKED":
        state = RangeState385.BLOCKED
    else:
        state = RangeState385.MATCH if r.candidate_match is True else RangeState385.NONMATCH
    return B4SettlementIngredient545(state,r.reason,prior,r)


def inspect_b4_settlement545_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                     variant_id: str, plan: B4SettlementPlan545) -> RangeEnginePreview385:
    if type(plan) is not B4SettlementPlan545 or type(plan.prior) is not B4SessionPlan544:
        raise ValueError("MST_545_EXACT_SESSION_PLAN")
    cast(Callable[[B8SettlementPlan427],None],validate_settlement427)(plan.settlement)
    preview = inspect_b4_session544_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    route,prior = preview.assessments[-1]
    if type(prior) is not B4SessionIngredient544:
        raise ValueError("MST_545_EXACT_SESSION_PROOF")
    return RangeEnginePreview385(preview.assessments[:-1]+((route,_settlement545(plan,prior,strategy)),))
