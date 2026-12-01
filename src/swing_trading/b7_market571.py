"""§571 B7 aligned benchmark evidence at R0 and RF, never market approval."""
from dataclasses import dataclass
from datetime import datetime
from typing import Callable, cast

from .b1_market506 import B1MarketWindow506, B1MarketIngredient506, _validate506, _market506
from .b1_market507 import _lineage507
from .b7_bound570 import B7BoundPlan570, B7BoundIngredient570, inspect_b7_bound570_preview
from .b2_context516 import rows516, eligible516
from .contracts import Strategy
from .market_data import Timeframe
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385


@dataclass(frozen=True)
class B7MarketPlan571:
    prior: B7BoundPlan570
    r0: B1MarketWindow506
    rf: B1MarketWindow506


@dataclass(frozen=True)
class B7MarketIngredient571:
    state: RangeState385
    reason: str
    private_prior: B7BoundIngredient570
    private_r0_market: B1MarketIngredient506 | None = None
    private_rf_market: B1MarketIngredient506 | None = None


def _market571(inputs: BaselineResolvedInputs, p: B7MarketPlan571,
               prior: B7BoundIngredient570) -> B7MarketIngredient571:
    if prior.state is not RangeState385.MATCH or prior.private_rf_bar is None:
        return B7MarketIngredient571(RangeState385.BLOCKED,"B7_BOUND_RF_NOT_MATCHED",prior)
    g=p.prior.prior
    trend=g.trend
    if trend is None or trend.rf is None:
        return B7MarketIngredient571(RangeState385.MISSING,"B7_EXPLICIT_TREND_WINDOWS_MISSING",prior)
    rc=eligible516(rows516(inputs,Timeframe.M15)[g.target_index],inputs.as_of_utc)
    if rc is None:
        return B7MarketIngredient571(RangeState385.BLOCKED,"B7_R0_ANCHOR_UNRESOLVED",prior)
    a=cast(Callable[[BaselineResolvedInputs, B1MarketWindow506, int, datetime, object], B1MarketIngredient506], _market506)(inputs,p.r0,trend.r0.stop,rc.market_bar_key.bar_start_utc,prior)
    if a.state.value!=RangeState385.MATCH.value:
        return B7MarketIngredient571(RangeState385(a.state.value),a.reason,prior,a)
    b=cast(Callable[[BaselineResolvedInputs, B1MarketWindow506, int, datetime, object], B1MarketIngredient506], _market506)(inputs,p.rf,trend.rf.stop,prior.private_rf_bar.market_bar_key.bar_start_utc,prior)
    state=RangeState385(b.state.value)
    if state is RangeState385.MATCH:
        same=p.r0==p.rf if p.r0.stock_stop==p.rf.stock_stop else cast(Callable[[BaselineResolvedInputs, B1MarketWindow506, B1MarketWindow506], bool], _lineage507)(inputs,p.r0,p.rf)
        if not same:
            return B7MarketIngredient571(RangeState385.BLOCKED,"B7_MARKET_DEFINITION_OR_LINEAGE_CHANGED",prior,a,b)
    return B7MarketIngredient571(state,b.reason,prior,a,b)


def inspect_b7_market571_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                 variant_id: str, plan: B7MarketPlan571) -> RangeEnginePreview385:
    if type(plan) is not B7MarketPlan571 or type(plan.prior) is not B7BoundPlan570:
        raise ValueError("MST_571_EXACT_PRIOR")
    cast(Callable[[B1MarketWindow506], None], _validate506)(plan.r0)
    cast(Callable[[B1MarketWindow506], None], _validate506)(plan.rf)
    a=inspect_b7_bound570_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior).assessments
    route,prior=a[-1]
    if type(prior) is not B7BoundIngredient570:
        raise ValueError("MST_571_EXACT_RF")
    return RangeEnginePreview385(a[:-1]+((route,_market571(inputs,plan,prior)),))
