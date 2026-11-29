"""§522 B2 later raw session candidate; never a fill."""
from dataclasses import dataclass
from decimal import Decimal
from typing import Callable, Protocol, cast

from .b2_context516 import B2Preview516, Rows516, eligible516, rows516, sequence516
from .b2_entry521 import B2EntryPlan521, B2EntryIngredient521, inspect_b2_entry521_preview
from .b2_risk520 import B2RiskIngredient520, _net520
from .b8_price_band426 import B8PriceBand426, B8PriceBandResult426, inspect_band426, validate_band426
from .causal_structure_geometry import _source_identity
from .contracts import Strategy
from .private_multitf_readiness import BaselineResolvedInputs
from .s1_context_preview439 import S1State439
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class B2SessionPlan522:
    prior: B2EntryPlan521
    target_index: int
    band: B8PriceBand426


@dataclass(frozen=True)
class B2SessionIngredient522:
    state: S1State439
    reason: str
    private_prior: B2EntryIngredient521
    private_band: B8PriceBandResult426 | None = None
    private_risk: B2RiskIngredient520 | None = None
    private_candidate: CanonicalCandleV12 | None = None


class _Band522(Protocol):
    def __call__(self, target: CanonicalCandleV12, p: B8PriceBand426, *,
                 max_entry: Decimal) -> B8PriceBandResult426: ...


def _validate522(p: B2SessionPlan522) -> None:
    if type(p) is not B2SessionPlan522 or type(p.prior) is not B2EntryPlan521:
        raise ValueError("MST_522_EXACT_PRIOR")
    if type(p.target_index) is not int or not p.prior.prior.prior.target_index < p.target_index < 512:
        raise ValueError("MST_522_LATER_TARGET_INDEX")
    cast(Callable[[B8PriceBand426],None],validate_band426)(p.band)


def _path522(rows: Rows516, p: B2SessionPlan522, target: CanonicalCandleV12,
             rf: CanonicalCandleV12) -> list[CanonicalCandleV12] | None:
    start = p.prior.prior.prior.target_index
    known = rf.verified_at_utc
    cutoff = target.market_bar_key.bar_start_utc
    if known is None or cutoff <= known:
        return None
    if any(s.market_bar_key.bar_start_utc > known for s in rows[start+1:p.target_index]):
        return None
    bars = sequence516(rows[start:p.target_index],cutoff)
    identity = cast(Callable[[CanonicalCandleV12],tuple[object,...]],_source_identity)
    if not bars or identity(bars[0]) != identity(target):
        return None
    return bars


def _grid522(p: B2SessionPlan522, entry: B2EntryIngredient521,
             target: CanonicalCandleV12) -> B2SessionIngredient522:
    risk = entry.private_prior
    cap,pivot = entry.private_max_entry,entry.private_pivot
    stop,resistance,atr = risk.private_stop,risk.private_target,risk.private_atr
    if cap is None or pivot is None or stop is None or resistance is None or atr is None:
        return B2SessionIngredient522(S1State439.BLOCKED,"RF_ENTRY_LEVELS_MISSING",entry)
    band = cast(_Band522,inspect_band426)(target,p.band,max_entry=cap)
    if band.state == "BLOCKED":
        return B2SessionIngredient522(S1State439.BLOCKED,band.reason,entry,band)
    if band.candidate_match is not True or not pivot < target.close < resistance:
        return B2SessionIngredient522(S1State439.NONMATCH,"RAW_GRID_OR_ENTRY_NONMATCH",entry,band)
    result = _net520(p.prior.prior.terms,risk.private_prior,target.close,stop,resistance,atr)
    return B2SessionIngredient522(result.state,"LATER_RAW_CLOSE_CANDIDATE_ONLY",entry,band,result,target)


def _shape522(p: B2SessionPlan522, entry: B2EntryIngredient521,
              bars: list[CanonicalCandleV12], target: CanonicalCandleV12) -> B2SessionIngredient522:
    risk = entry.private_prior
    stop = risk.private_stop
    support = risk.private_prior.private_prior.private_prior.private_context.private_support
    if stop is None or support is None:
        return B2SessionIngredient522(S1State439.BLOCKED,"STOP_OR_SUPPORT_MISSING",entry)
    if any(b.low <= stop or b.close < support for b in bars[1:]+[target]):
        return B2SessionIngredient522(S1State439.NONMATCH,"LATER_PATH_INVALIDATED",entry)
    return _grid522(p,entry,target)


def _session522(inputs: BaselineResolvedInputs, p: B2SessionPlan522,
                entry: B2EntryIngredient521) -> B2SessionIngredient522:
    if entry.state is not S1State439.MATCH:
        return B2SessionIngredient522(S1State439.BLOCKED,"RF_MAX_ENTRY_NOT_MATCHED",entry)
    g = p.prior.prior.prior
    rows = rows516(inputs,g.timeframe)
    if p.target_index >= len(rows):
        return B2SessionIngredient522(S1State439.MISSING,"LATER_RAW_BAR_MISSING",entry)
    target = eligible516(rows[p.target_index],inputs.as_of_utc)
    rf = eligible516(rows[g.target_index],inputs.as_of_utc)
    if target is None or rf is None:
        return B2SessionIngredient522(S1State439.BLOCKED,"LATER_RAW_BAR_NOT_CAUSAL",entry)
    bars = _path522(rows,p,target,rf)
    if bars is None:
        return B2SessionIngredient522(S1State439.BLOCKED,"LATER_RAW_PATH_NOT_CAUSAL",entry)
    return _shape522(p,entry,bars,target)


def inspect_b2_session522_preview(inputs: BaselineResolvedInputs, *, strategy: Strategy,
                                  variant_id: str, plan: B2SessionPlan522) -> B2Preview516:
    _validate522(plan)
    preview = inspect_b2_entry521_preview(inputs,strategy=strategy,variant_id=variant_id,plan=plan.prior)
    route,entry = preview.assessments[-1]
    if type(entry) is not B2EntryIngredient521:
        raise ValueError("MST_522_EXACT_ENTRY_PROOF")
    return B2Preview516(preview.assessments[:-1]+((route,_session522(inputs,plan,entry)),))
