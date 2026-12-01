"""§565 B6 first later raw session candidate; never a fill."""
from dataclasses import dataclass
from decimal import Decimal
from typing import Callable, Protocol, cast

from .b2_context516 import Rows516, eligible516, history516, rows516, sequence516
from .b6_entry564 import B6EntryPlan564, B6EntryIngredient564, inspect_b6_entry564_preview
from .b6_risk563 import B6RiskIngredient563, _net563
from .b6_volume562 import B6VolumePlan562, _frame562
from .b8_price_band426 import B8PriceBand426, B8PriceBandResult426, inspect_band426, validate_band426
from .causal_structure_geometry import _source_identity
from .contracts import Strategy
from .market_data import Timeframe
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .s1_context_preview439 import S1State439
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B6SessionPlan565:
    prior: B6EntryPlan564
    target_index: int
    d1_stop: int
    band: B8PriceBand426


@dataclass(frozen=True)
class B6SessionIngredient565:
    state: RangeState385
    reason: str
    private_prior: B6EntryIngredient564
    private_band: B8PriceBandResult426 | None = None
    private_risk: B6RiskIngredient563 | None = None
    private_candidate: CanonicalCandleV12 | None = None


class _Band565(Protocol):
    def __call__(self, target: CanonicalCandleV12, p: B8PriceBand426, *,
                 max_entry: Decimal) -> B8PriceBandResult426: ...


def _index565(g: B6VolumePlan562) -> int:
    rf = g.prior.rf
    if rf is None or type(rf.breakout_index) is not int:
        raise ValueError("MST_565_EXACT_RF_INDEX")
    return rf.breakout_index


def _validate565(p: B6SessionPlan565) -> None:
    if type(p) is not B6SessionPlan565 or type(p.prior) is not B6EntryPlan564:
        raise ValueError("MST_565_EXACT_PRIOR")
    g = p.prior.prior.prior
    if type(p.target_index) is not int or not _index565(g) < p.target_index < 512:
        raise ValueError("MST_565_LATER_TARGET_INDEX")
    if type(p.d1_stop) is not int or not p.prior.prior.terms.atr_stop <= p.d1_stop <= 512:
        raise ValueError("MST_565_LATEST_D1_PREFIX")
    if _frame562(g) is Timeframe.D1 and p.d1_stop != p.target_index:
        raise ValueError("MST_565_EXACT_D1_TARGET_PREFIX")
    cast(Callable[[B8PriceBand426],None],validate_band426)(p.band)


def _path565(rows: Rows516, p: B6SessionPlan565, target: CanonicalCandleV12,
             rf: CanonicalCandleV12) -> list[CanonicalCandleV12] | None:
    start = _index565(p.prior.prior.prior)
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


def _intact565(risk: B6RiskIngredient563, bars: list[CanonicalCandleV12]) -> RangeState385:
    stop = risk.private_stop
    former = risk.private_base_floor
    if stop is None or former is None:
        return RangeState385.BLOCKED
    return RangeState385.NONMATCH if any(b.low <= stop or b.close < former for b in bars) else RangeState385.MATCH


def _daily565(inputs: BaselineResolvedInputs, p: B6SessionPlan565,
              risk: B6RiskIngredient563, target: CanonicalCandleV12) -> RangeState385:
    start = p.prior.prior.terms.atr_stop
    rows,state = history516(rows516(inputs,Timeframe.D1),start-1,p.d1_stop,target)
    if rows is None:
        return RangeState385.MISSING if state is S1State439.MISSING else RangeState385.BLOCKED
    bars = sequence516(rows,target.market_bar_key.bar_start_utc)
    if bars is None:
        return RangeState385.BLOCKED
    return _intact565(risk,bars[1:])


def _grid565(p: B6SessionPlan565, entry: B6EntryIngredient564,
             target: CanonicalCandleV12) -> B6SessionIngredient565:
    risk = entry.private_prior
    cap,pivot = entry.private_max_entry,entry.private_pivot
    stop,resistance,atr = risk.private_stop,risk.private_target,risk.private_atr
    if cap is None or pivot is None or stop is None or resistance is None or atr is None:
        return B6SessionIngredient565(RangeState385.BLOCKED,"RF_ENTRY_LEVELS_MISSING",entry)
    band = cast(_Band565,inspect_band426)(target,p.band,max_entry=cap)
    if band.state == "BLOCKED":
        return B6SessionIngredient565(RangeState385.BLOCKED,band.reason,entry,band)
    if band.candidate_match is not True or not pivot < target.close < resistance:
        return B6SessionIngredient565(RangeState385.NONMATCH,"RAW_GRID_OR_ENTRY_NONMATCH",entry,band)
    floor = risk.private_base_floor
    if floor is None:
        return B6SessionIngredient565(RangeState385.BLOCKED,"RF_BASE_FLOOR_MISSING",entry,band)
    result = _net563(p.prior.prior.terms,risk.private_prior,target.close,resistance,atr,(pivot,floor))
    return B6SessionIngredient565(result.state,"LATER_RAW_CLOSE_CANDIDATE_ONLY",entry,band,result,target)


def _session565(inputs: BaselineResolvedInputs, p: B6SessionPlan565,
                entry: B6EntryIngredient564) -> B6SessionIngredient565:
    if entry.state is not RangeState385.MATCH:
        return B6SessionIngredient565(RangeState385.BLOCKED,"RF_MAX_ENTRY_NOT_MATCHED",entry)
    g = p.prior.prior.prior
    rows = rows516(inputs,_frame562(g))
    if p.target_index >= len(rows):
        return B6SessionIngredient565(RangeState385.MISSING,"LATER_RAW_BAR_MISSING",entry)
    target = eligible516(rows[p.target_index],inputs.as_of_utc)
    rf = eligible516(rows[_index565(g)],inputs.as_of_utc)
    if target is None or rf is None or rf != entry.private_prior.private_prior.private_volume_bar:
        return B6SessionIngredient565(RangeState385.BLOCKED,"LATER_RAW_BAR_NOT_CAUSAL",entry)
    bars = _path565(rows,p,target,rf)
    if bars is None:
        return B6SessionIngredient565(RangeState385.BLOCKED,"LATER_RAW_PATH_NOT_CAUSAL",entry)
    state = _daily565(inputs,p,entry.private_prior,target)
    if state is not RangeState385.MATCH:
        return B6SessionIngredient565(state,"LATER_D1_SUPPORT_NOT_INTACT",entry)
    state = _intact565(entry.private_prior,bars[1:]+[target])
    if state is not RangeState385.MATCH:
        return B6SessionIngredient565(state,"LATER_PATH_INVALIDATED",entry)
    return _grid565(p,entry,target)


def inspect_b6_session565_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                  variant_id: str, plan: B6SessionPlan565) -> RangeEnginePreview385:
    _validate565(plan)
    preview = inspect_b6_entry564_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    route,entry = preview.assessments[-1]
    if type(entry) is not B6EntryIngredient564:
        raise ValueError("MST_565_EXACT_ENTRY_PROOF")
    return RangeEnginePreview385(preview.assessments[:-1]+((route,_session565(inputs,plan,entry)),))
