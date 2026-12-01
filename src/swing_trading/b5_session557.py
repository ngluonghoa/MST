"""§557 B5 first later raw session candidate; never a fill."""
from dataclasses import dataclass
from decimal import Decimal
from typing import Callable, Protocol, cast

from .b2_context516 import Rows516, eligible516, history516, rows516, sequence516
from .b5_entry556 import B5EntryPlan556, B5EntryIngredient556, inspect_b5_entry556_preview
from .b5_risk555 import B5RiskIngredient555, _net555
from .b8_price_band426 import B8PriceBand426, B8PriceBandResult426, inspect_band426, validate_band426
from .causal_structure_geometry import _source_identity
from .contracts import Strategy
from .market_data import Timeframe
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .s1_context_preview439 import S1State439
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B5SessionPlan557:
    prior: B5EntryPlan556
    target_index: int
    d1_stop: int
    band: B8PriceBand426


@dataclass(frozen=True)
class B5SessionIngredient557:
    state: RangeState385
    reason: str
    private_prior: B5EntryIngredient556
    private_band: B8PriceBandResult426 | None = None
    private_risk: B5RiskIngredient555 | None = None
    private_candidate: CanonicalCandleV12 | None = None


class _Band557(Protocol):
    def __call__(self, target: CanonicalCandleV12, p: B8PriceBand426, *,
                 max_entry: Decimal) -> B8PriceBandResult426: ...


def _validate557(p: B5SessionPlan557) -> None:
    if type(p) is not B5SessionPlan557 or type(p.prior) is not B5EntryPlan556:
        raise ValueError("MST_557_EXACT_PRIOR")
    g = p.prior.prior.prior
    if type(p.target_index) is not int or not g.target_index < p.target_index < 512:
        raise ValueError("MST_557_LATER_TARGET_INDEX")
    if type(p.d1_stop) is not int or not p.prior.prior.terms.atr_stop <= p.d1_stop <= 512:
        raise ValueError("MST_557_LATEST_D1_PREFIX")
    if g.timeframe is Timeframe.D1 and p.d1_stop != p.target_index:
        raise ValueError("MST_557_EXACT_D1_TARGET_PREFIX")
    cast(Callable[[B8PriceBand426],None],validate_band426)(p.band)


def _path557(rows: Rows516, p: B5SessionPlan557, target: CanonicalCandleV12,
             rf: CanonicalCandleV12) -> list[CanonicalCandleV12] | None:
    start = p.prior.prior.prior.target_index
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


def _intact557(risk: B5RiskIngredient555, bars: list[CanonicalCandleV12]) -> RangeState385:
    stop = risk.private_stop
    former = risk.private_prior.private_prior.private_prior.private_pivot
    if stop is None or former is None:
        return RangeState385.BLOCKED
    return RangeState385.NONMATCH if any(b.low <= stop or b.close < former for b in bars) else RangeState385.MATCH


def _daily557(inputs: BaselineResolvedInputs, p: B5SessionPlan557,
              risk: B5RiskIngredient555, target: CanonicalCandleV12) -> RangeState385:
    start = p.prior.prior.terms.atr_stop
    rows,state = history516(rows516(inputs,Timeframe.D1),start-1,p.d1_stop,target)
    if rows is None:
        return RangeState385.MISSING if state is S1State439.MISSING else RangeState385.BLOCKED
    bars = sequence516(rows,target.market_bar_key.bar_start_utc)
    if bars is None:
        return RangeState385.BLOCKED
    return _intact557(risk,bars[1:])


def _grid557(p: B5SessionPlan557, entry: B5EntryIngredient556,
             target: CanonicalCandleV12) -> B5SessionIngredient557:
    risk = entry.private_prior
    cap,pivot = entry.private_max_entry,entry.private_pivot
    stop,resistance,atr = risk.private_stop,risk.private_target,risk.private_atr
    if cap is None or pivot is None or stop is None or resistance is None or atr is None:
        return B5SessionIngredient557(RangeState385.BLOCKED,"RF_ENTRY_LEVELS_MISSING",entry)
    band = cast(_Band557,inspect_band426)(target,p.band,max_entry=cap)
    if band.state == "BLOCKED":
        return B5SessionIngredient557(RangeState385.BLOCKED,band.reason,entry,band)
    if band.candidate_match is not True or not pivot < target.close < resistance:
        return B5SessionIngredient557(RangeState385.NONMATCH,"RAW_GRID_OR_ENTRY_NONMATCH",entry,band)
    result = _net555(p.prior.prior.terms,risk.private_prior,target.close,stop,resistance,atr)
    return B5SessionIngredient557(result.state,"LATER_RAW_CLOSE_CANDIDATE_ONLY",entry,band,result,target)


def _session557(inputs: BaselineResolvedInputs, p: B5SessionPlan557,
                entry: B5EntryIngredient556) -> B5SessionIngredient557:
    if entry.state is not RangeState385.MATCH:
        return B5SessionIngredient557(RangeState385.BLOCKED,"RF_MAX_ENTRY_NOT_MATCHED",entry)
    g = p.prior.prior.prior
    rows = rows516(inputs,g.timeframe)
    if p.target_index >= len(rows):
        return B5SessionIngredient557(RangeState385.MISSING,"LATER_RAW_BAR_MISSING",entry)
    target = eligible516(rows[p.target_index],inputs.as_of_utc)
    rf = eligible516(rows[g.target_index],inputs.as_of_utc)
    if target is None or rf is None or rf != entry.private_prior.private_prior.private_volume_bar:
        return B5SessionIngredient557(RangeState385.BLOCKED,"LATER_RAW_BAR_NOT_CAUSAL",entry)
    bars = _path557(rows,p,target,rf)
    if bars is None:
        return B5SessionIngredient557(RangeState385.BLOCKED,"LATER_RAW_PATH_NOT_CAUSAL",entry)
    state = _daily557(inputs,p,entry.private_prior,target)
    if state is not RangeState385.MATCH:
        return B5SessionIngredient557(state,"LATER_D1_SUPPORT_NOT_INTACT",entry)
    state = _intact557(entry.private_prior,bars[1:]+[target])
    if state is not RangeState385.MATCH:
        return B5SessionIngredient557(state,"LATER_PATH_INVALIDATED",entry)
    return _grid557(p,entry,target)


def inspect_b5_session557_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                  variant_id: str, plan: B5SessionPlan557) -> RangeEnginePreview385:
    _validate557(plan)
    preview = inspect_b5_entry556_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    route,entry = preview.assessments[-1]
    if type(entry) is not B5EntryIngredient556:
        raise ValueError("MST_557_EXACT_ENTRY_PROOF")
    return RangeEnginePreview385(preview.assessments[:-1]+((route,_session557(inputs,plan,entry)),))
