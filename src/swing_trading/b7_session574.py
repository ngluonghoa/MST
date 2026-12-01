"""§574 B7 first later raw session candidate; never a fill."""
from dataclasses import dataclass
from decimal import Decimal
from typing import Callable, Protocol, cast

from .b2_context516 import Rows516, eligible516, history516, rows516, sequence516
from .b7_entry573 import B7EntryPlan573, B7EntryIngredient573, inspect_b7_entry573_preview
from .b7_risk572 import B7RiskIngredient572, _net572
from .b7_market571 import B7MarketPlan571
from .b8_price_band426 import B8PriceBand426, B8PriceBandResult426, inspect_band426, validate_band426
from .causal_structure_geometry import _source_identity
from .contracts import Strategy
from .market_data import Timeframe
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .s1_context_preview439 import S1State439
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B7SessionPlan574:
    prior: B7EntryPlan573
    target_index: int
    d1_stop: int
    band: B8PriceBand426


@dataclass(frozen=True)
class B7SessionIngredient574:
    state: RangeState385
    reason: str
    private_prior: B7EntryIngredient573
    private_band: B8PriceBandResult426 | None = None
    private_risk: B7RiskIngredient572 | None = None
    private_candidate: CanonicalCandleV12 | None = None


class _Band574(Protocol):
    def __call__(self, target: CanonicalCandleV12, p: B8PriceBand426, *,
                 max_entry: Decimal) -> B8PriceBandResult426: ...


def _frame574(g: B7MarketPlan571) -> Timeframe:
    rf=g.prior.prior.rf
    if rf is None:
        raise ValueError("MST_574_EXACT_RF_FRAME")
    return rf.timeframe


def _index574(g: B7MarketPlan571) -> int:
    rf = g.prior.prior.rf
    if rf is None or type(rf.breakout_index) is not int:
        raise ValueError("MST_574_EXACT_RF_INDEX")
    return rf.breakout_index


def _validate574(p: B7SessionPlan574) -> None:
    if type(p) is not B7SessionPlan574 or type(p.prior) is not B7EntryPlan573:
        raise ValueError("MST_574_EXACT_PRIOR")
    g = p.prior.prior.prior
    if type(p.target_index) is not int or not _index574(g) < p.target_index < 512:
        raise ValueError("MST_574_LATER_TARGET_INDEX")
    if type(p.d1_stop) is not int or p.d1_stop != p.prior.prior.terms.atr_stop:
        raise ValueError("MST_574_LATEST_D1_PREFIX")
    if _frame574(g) is Timeframe.D1 and p.d1_stop != p.target_index:
        raise ValueError("MST_574_EXACT_D1_TARGET_PREFIX")
    cast(Callable[[B8PriceBand426],None],validate_band426)(p.band)


def _path574(rows: Rows516, p: B7SessionPlan574, target: CanonicalCandleV12,
             rf: CanonicalCandleV12) -> list[CanonicalCandleV12] | None:
    start = _index574(p.prior.prior.prior)
    known = rf.verified_at_utc
    cutoff = target.market_bar_key.bar_start_utc
    if known is None or cutoff <= known:
        return None
    if any(s.market_bar_key.bar_start_utc >= known for s in rows[start+1:p.target_index]):
        return None
    bars = sequence516(rows[start:p.target_index],cutoff)
    identity = cast(Callable[[CanonicalCandleV12],tuple[object,...]],_source_identity)
    if not bars or identity(bars[0]) != identity(target):
        return None
    return bars


def _intact574(risk: B7RiskIngredient572, bars: list[CanonicalCandleV12]) -> RangeState385:
    stop = risk.private_stop
    former = risk.private_base_floor
    if stop is None or former is None:
        return RangeState385.BLOCKED
    return RangeState385.NONMATCH if any(b.low <= stop or b.close < former for b in bars) else RangeState385.MATCH


def _daily574(inputs: BaselineResolvedInputs, p: B7SessionPlan574,
              risk: B7RiskIngredient572, target: CanonicalCandleV12) -> RangeState385:
    start = p.prior.prior.terms.atr_stop
    rows,state = history516(rows516(inputs,Timeframe.D1),start-1,p.d1_stop,target)
    if rows is None:
        return RangeState385.MISSING if state is S1State439.MISSING else RangeState385.BLOCKED
    bars = sequence516(rows,target.market_bar_key.bar_start_utc)
    if bars is None:
        return RangeState385.BLOCKED
    return _intact574(risk,bars[1:])


def _grid574(p: B7SessionPlan574, entry: B7EntryIngredient573,
             target: CanonicalCandleV12) -> B7SessionIngredient574:
    risk = entry.private_prior
    cap,pivot = entry.private_max_entry,entry.private_pivot
    stop,resistance,atr = risk.private_stop,risk.private_target,risk.private_atr
    if cap is None or pivot is None or stop is None or resistance is None or atr is None:
        return B7SessionIngredient574(RangeState385.BLOCKED,"RF_ENTRY_LEVELS_MISSING",entry)
    band = cast(_Band574,inspect_band426)(target,p.band,max_entry=cap)
    if band.state == "BLOCKED":
        return B7SessionIngredient574(RangeState385.BLOCKED,band.reason,entry,band)
    if band.candidate_match is not True or not pivot < target.close < resistance:
        return B7SessionIngredient574(RangeState385.NONMATCH,"RAW_GRID_OR_ENTRY_NONMATCH",entry,band)
    floor = risk.private_base_floor
    if floor is None:
        return B7SessionIngredient574(RangeState385.BLOCKED,"RF_SUPPORT_FLOOR_MISSING",entry,band)
    result = _net572(p.prior.prior.terms,risk.private_prior,target.close,resistance,atr,(pivot,floor))
    return B7SessionIngredient574(result.state,"LATER_RAW_CLOSE_CANDIDATE_ONLY",entry,band,result,target)


def _session574(inputs: BaselineResolvedInputs, p: B7SessionPlan574,
                entry: B7EntryIngredient573) -> B7SessionIngredient574:
    if entry.state is not RangeState385.MATCH:
        return B7SessionIngredient574(RangeState385.BLOCKED,"RF_MAX_ENTRY_NOT_MATCHED",entry)
    g = p.prior.prior.prior
    rows = rows516(inputs,_frame574(g))
    if p.target_index >= len(rows):
        return B7SessionIngredient574(RangeState385.MISSING,"LATER_RAW_BAR_MISSING",entry)
    target = eligible516(rows[p.target_index],inputs.as_of_utc)
    rf = eligible516(rows[_index574(g)],inputs.as_of_utc)
    if target is None or rf is None or rf != entry.private_prior.private_prior.private_prior.private_rf_bar:
        return B7SessionIngredient574(RangeState385.BLOCKED,"LATER_RAW_BAR_NOT_CAUSAL",entry)
    bars = _path574(rows,p,target,rf)
    if bars is None:
        return B7SessionIngredient574(RangeState385.BLOCKED,"LATER_RAW_PATH_NOT_CAUSAL",entry)
    state = _daily574(inputs,p,entry.private_prior,target)
    if state is not RangeState385.MATCH:
        return B7SessionIngredient574(state,"LATER_D1_PREFIX_CHANGED_OR_NOT_INTACT",entry)
    state = _intact574(entry.private_prior,bars[1:]+[target])
    if state is not RangeState385.MATCH:
        return B7SessionIngredient574(state,"LATER_PATH_INVALIDATED",entry)
    return _grid574(p,entry,target)


def inspect_b7_session574_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                  variant_id: str, plan: B7SessionPlan574) -> RangeEnginePreview385:
    _validate574(plan)
    preview = inspect_b7_entry573_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    route,entry = preview.assessments[-1]
    if type(entry) is not B7EntryIngredient573:
        raise ValueError("MST_574_EXACT_ENTRY_PROOF")
    return RangeEnginePreview385(preview.assessments[:-1]+((route,_session574(inputs,plan,entry)),))
