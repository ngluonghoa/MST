"""§549 B5 exact causal prior breakout event candidate; no action authority."""
from dataclasses import dataclass
from typing import Callable, cast

from .b2_context516 import _Router516
from .contracts import Strategy
from .phase_input_routing369 import route_phase_inputs
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .s6_breakout479 import S6BreakoutPlan479, S6Ingredient479, _validate479, _r0479


@dataclass(frozen=True)
class B5BreakoutPlan549:
    """Explicit common bullish-origin geometry; does not import S6 failure state."""
    origin: S6BreakoutPlan479


@dataclass(frozen=True)
class B5BreakoutIngredient549:
    state: RangeState385
    reason: str
    private_origin: S6Ingredient479


def inspect_b5_breakout549_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                   variant_id: str, plan: B5BreakoutPlan549) -> RangeEnginePreview385:
    if type(plan) is not B5BreakoutPlan549 or type(plan.origin) is not S6BreakoutPlan479:
        raise ValueError("MST_549_EXACT_ORIGIN_PLAN")
    if type(strategy) is not Strategy or variant_id not in ("B5/E_RECLAIM", "B5/E_FAILED_BREAK"):
        raise ValueError("MST_549_EXPLICIT_B5_VARIANT")
    cast(Callable[[S6BreakoutPlan479], None], _validate479)(plan.origin)
    origin = cast(Callable[[BaselineResolvedInputs, S6BreakoutPlan479], S6Ingredient479],
                  _r0479)(inputs, plan.origin)
    route = cast(_Router516, route_phase_inputs)(inputs, zone_id="B5", strategy=strategy,
        variant_id=variant_id, phase="R0", selected_frame=plan.origin.timeframe)
    result = B5BreakoutIngredient549(RangeState385(origin.state.value), origin.reason, origin)
    return RangeEnginePreview385(((route, result),))
