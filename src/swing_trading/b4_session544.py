"""§544 B4 first later raw session candidate; never a fill."""
from dataclasses import dataclass
from decimal import Decimal
from typing import Callable, Protocol, cast

from .b2_context516 import Rows516, eligible516, history516, rows516, sequence516
from .b4_entry543 import B4EntryPlan543, B4EntryIngredient543, inspect_b4_entry543_preview
from .b4_risk542 import B4RiskIngredient542, _net542
from .b8_price_band426 import B8PriceBand426, B8PriceBandResult426, inspect_band426, validate_band426
from .causal_structure_geometry import _source_identity
from .contracts import Strategy
from .market_data import Timeframe
from .private_multitf_readiness import BaselineResolvedInputs
from .range_baseline_preview385 import RangeEnginePreview385, RangeState385
from .s1_context_preview439 import S1State439
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B4SessionPlan544:
    prior: B4EntryPlan543
    target_index: int
    d1_stop: int
    band: B8PriceBand426


@dataclass(frozen=True)
class B4SessionIngredient544:
    state: RangeState385
    reason: str
    private_prior: B4EntryIngredient543
    private_band: B8PriceBandResult426 | None = None
    private_risk: B4RiskIngredient542 | None = None
    private_candidate: CanonicalCandleV12 | None = None


class _Band544(Protocol):
    def __call__(self, target: CanonicalCandleV12, p: B8PriceBand426, *,
                 max_entry: Decimal) -> B8PriceBandResult426: ...


def _validate544(p: B4SessionPlan544) -> None:
    if type(p) is not B4SessionPlan544 or type(p.prior) is not B4EntryPlan543:
        raise ValueError("MST_544_EXACT_PRIOR")
    g = p.prior.prior.prior
    if type(p.target_index) is not int or not g.target_index < p.target_index < 512:
        raise ValueError("MST_544_LATER_TARGET_INDEX")
    if type(p.d1_stop) is not int or not g.d1_stop <= p.d1_stop <= 512:
        raise ValueError("MST_544_LATEST_D1_PREFIX")
    if g.timeframe is Timeframe.D1 and p.d1_stop != p.target_index:
        raise ValueError("MST_544_EXACT_D1_TARGET_PREFIX")
    cast(Callable[[B8PriceBand426],None],validate_band426)(p.band)


def _path544(rows: Rows516, p: B4SessionPlan544, target: CanonicalCandleV12,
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


def _intact544(risk: B4RiskIngredient542, bars: list[CanonicalCandleV12]) -> RangeState385:
    stop = risk.private_stop
    early = risk.private_prior.private_prior
    hl,bottom = early.private_hl,early.private_prior.private_prior_bottom
    if stop is None or hl is None or bottom is None:
        return RangeState385.BLOCKED
    return RangeState385.NONMATCH if any(b.low <= stop or b.low <= bottom or b.close < hl for b in bars) else RangeState385.MATCH


def _daily544(inputs: BaselineResolvedInputs, p: B4SessionPlan544,
              risk: B4RiskIngredient542, target: CanonicalCandleV12) -> RangeState385:
    start = p.prior.prior.prior.d1_stop
    rows,state = history516(rows516(inputs,Timeframe.D1),start-1,p.d1_stop,target)
    if rows is None:
        return RangeState385.MISSING if state is S1State439.MISSING else RangeState385.BLOCKED
    bars = sequence516(rows,target.market_bar_key.bar_start_utc)
    if bars is None:
        return RangeState385.BLOCKED
    return _intact544(risk,bars[1:])


def _grid544(p: B4SessionPlan544, entry: B4EntryIngredient543,
             target: CanonicalCandleV12) -> B4SessionIngredient544:
    risk = entry.private_prior
    cap,pivot = entry.private_max_entry,entry.private_pivot
    stop,resistance,atr = risk.private_stop,risk.private_target,risk.private_atr
    if cap is None or pivot is None or stop is None or resistance is None or atr is None:
        return B4SessionIngredient544(RangeState385.BLOCKED,"RF_ENTRY_LEVELS_MISSING",entry)
    band = cast(_Band544,inspect_band426)(target,p.band,max_entry=cap)
    if band.state == "BLOCKED":
        return B4SessionIngredient544(RangeState385.BLOCKED,band.reason,entry,band)
    if band.candidate_match is not True or not pivot < target.close < resistance:
        return B4SessionIngredient544(RangeState385.NONMATCH,"RAW_GRID_OR_ENTRY_NONMATCH",entry,band)
    result = _net542(p.prior.prior.terms,risk.private_prior,target.close,stop,resistance,atr)
    return B4SessionIngredient544(result.state,"LATER_RAW_CLOSE_CANDIDATE_ONLY",entry,band,result,target)


def _session544(inputs: BaselineResolvedInputs, p: B4SessionPlan544,
                entry: B4EntryIngredient543) -> B4SessionIngredient544:
    if entry.state is not RangeState385.MATCH:
        return B4SessionIngredient544(RangeState385.BLOCKED,"RF_MAX_ENTRY_NOT_MATCHED",entry)
    g = p.prior.prior.prior
    rows = rows516(inputs,g.timeframe)
    if p.target_index >= len(rows):
        return B4SessionIngredient544(RangeState385.MISSING,"LATER_RAW_BAR_MISSING",entry)
    target = eligible516(rows[p.target_index],inputs.as_of_utc)
    rf = eligible516(rows[g.target_index],inputs.as_of_utc)
    if target is None or rf is None:
        return B4SessionIngredient544(RangeState385.BLOCKED,"LATER_RAW_BAR_NOT_CAUSAL",entry)
    bars = _path544(rows,p,target,rf)
    if bars is None:
        return B4SessionIngredient544(RangeState385.BLOCKED,"LATER_RAW_PATH_NOT_CAUSAL",entry)
    state = _daily544(inputs,p,entry.private_prior,target)
    if state is not RangeState385.MATCH:
        return B4SessionIngredient544(state,"LATER_D1_HL_NOT_INTACT",entry)
    state = _intact544(entry.private_prior,bars[1:]+[target])
    if state is not RangeState385.MATCH:
        return B4SessionIngredient544(state,"LATER_PATH_INVALIDATED",entry)
    return _grid544(p,entry,target)


def inspect_b4_session544_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                  variant_id: str, plan: B4SessionPlan544) -> RangeEnginePreview385:
    _validate544(plan)
    preview = inspect_b4_entry543_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    route,entry = preview.assessments[-1]
    if type(entry) is not B4EntryIngredient543:
        raise ValueError("MST_544_EXACT_ENTRY_PROOF")
    return RangeEnginePreview385(preview.assessments[:-1]+((route,_session544(inputs,plan,entry)),))
