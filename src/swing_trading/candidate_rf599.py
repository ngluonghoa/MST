"""§599 exact price trigger references for additional strict candidate zones."""
from dataclasses import dataclass
from datetime import datetime
from typing import Callable

from .b1_major508 import B1MajorPlan508
from .b1_market507 import B1MarketPlan507
from .b1_strict515 import B1StrictPlan515
from .b2_context516 import eligible516, rows516
from .s6_holdings484 import S6StrictPlan485
from .s4_holdings471 import S4StrictPlan472
from .b8_causal_execution579 import B8StrictPlan588
from .b5_strict561 import B5StrictPlan561
from .b4_strict548 import B4StrictPlan548
from .b2_strict526 import B2StrictPlan526
from .b3_strict537 import B3StrictPlan537
from .b6_strict569 import B6StrictPlan569
from .b6_volume562 import _frame562
from .b7_strict578 import B7StrictPlan578
from .s1_context_preview439 import S1ContextPlan439
from .s2_context448 import S2ContextPlan448
from .s3_context454 import S3ContextPlan454
from .s3_holdings465 import S3StrictPlan466
from .s3_tp_event463 import S3TPConfirmPlan464
from .s5_holdings477 import S5StrictPlan478
from .s7_holdings490 import S7StrictPlan491
from .s8_holdings497 import S8StrictPlan498
from .market_data import Timeframe
from .phase_input_routing369 import RoutedPhaseInputs
from .private_multitf_readiness import BaselineResolvedInputs
from .source_quality import CanonicalCandleV12


@dataclass(frozen=True)
class RFRef599:
    frame: Timeframe
    index: int
    event_id: str | None = None
    revision: str | None = None
    known_at: datetime | None = None
    bar_start: datetime | None = None
    weekly_index: int | None = None


def _b1599(plan: object) -> RFRef599 | None:
    if type(plan) is not B1StrictPlan515:
        return None
    market = plan.scenario.prior.prior.prior.prior.prior.prior
    if type(market) is B1MajorPlan508:
        g = market.prior.prior.prior.geometry
        return RFRef599(Timeframe.D1, g.target_index, weekly_index=market.weekly_target_index)
    if type(market) is B1MarketPlan507:
        return RFRef599(Timeframe.D1, market.prior.prior.geometry.target_index)
    return None


TARGETS599: dict[str, Callable[[object], RFRef599 | None]] = {"B1": _b1599}


def target599(zone: str, plan: object) -> RFRef599 | None:
    fn = TARGETS599.get(zone)
    if fn is None:
        return None
    try:
        return fn(plan)
    except AttributeError:
        # A malformed private request is never a fallback target.
        return None


def frame599(route: RoutedPhaseInputs, ref: RFRef599) -> Timeframe | None:
    if route.choice_frames:
        return ref.frame if route.selected_frame is ref.frame else None
    if route.fixed_frames:
        return ref.frame if ref.frame in route.fixed_frames else None
    return ref.frame if route.zone_id in ("S3", "S5") else None


def _bar599(inputs: BaselineResolvedInputs, frame: Timeframe, index: int) -> CanonicalCandleV12 | None:
    rows = rows516(inputs, frame)
    if type(index) is not int or not 0 <= index < len(rows):
        return None
    bar = eligible516(rows[index], inputs.as_of_utc)
    return bar if bar is not None and bar.verified_at_utc is not None else None


def _event599(ref: RFRef599, bar: CanonicalCandleV12) -> str | None:
    if ref.bar_start is not None and ref.bar_start != bar.market_bar_key.bar_start_utc:
        return None
    if ref.event_id is None:
        return bar.source_event_ids[0] if len(bar.source_event_ids) == 1 else None
    if (ref.revision != bar.observation_revision.source_revision_or_payload_digest
            or ref.known_at != bar.verified_at_utc or bar.source_event_ids.count(ref.event_id) != 1):
        return None
    return ref.event_id


def resolve599(inputs: BaselineResolvedInputs, ref: RFRef599) -> tuple[str, CanonicalCandleV12, CanonicalCandleV12 | None] | None:
    bar = _bar599(inputs, ref.frame, ref.index)
    if bar is None or bar.verified_at_utc is None:
        return None
    event = _event599(ref, bar)
    if event is None:
        return None
    weekly = None
    if ref.weekly_index is not None:
        weekly = _bar599(inputs, Timeframe.W1, ref.weekly_index)
        if weekly is None or weekly.market_bar_key.bar_start_utc < bar.verified_at_utc:
            return None
    return event, bar, weekly


def _b3600(plan: object) -> RFRef599 | None:
    if type(plan) is not B3StrictPlan537:
        return None
    g = plan.scenario.prior.prior.prior.prior.prior.prior
    return RFRef599(g.timeframe,g.target_index,g.event_id,g.event_revision,g.event_known_at_utc)

TARGETS599["B3"] = _b3600


def _b6601(plan: object) -> RFRef599 | None:
    if type(plan) is not B6StrictPlan569:
        return None
    v = plan.scenario.prior.prior.prior.prior.prior.prior
    rf = v.prior.rf
    if rf is None:
        return None
    return RFRef599(_frame562(v),rf.breakout_index,v.event_id,v.event_revision,v.event_known_at_utc)

TARGETS599["B6"] = _b6601


def _b7602(plan: object) -> RFRef599 | None:
    if type(plan) is not B7StrictPlan578:
        return None
    b = plan.scenario.prior.prior.prior.prior.prior.prior.prior
    rf = b.prior.rf
    if rf is None:
        return None
    return RFRef599(rf.timeframe,rf.breakout_index,b.rf_event_id,b.rf_revision,b.rf_known_at_utc)

TARGETS599["B7"] = _b7602


def _s1603(plan: object) -> RFRef599 | None:
    if type(plan) is not S1ContextPlan439 or not plan.strict_candidate_evidence or plan.rf is None:
        return None
    weekly = plan.major.target_index if plan.major is not None else None
    return RFRef599(Timeframe.D1,plan.rf.target_index,weekly_index=weekly)

TARGETS599["S1"] = _s1603


def _s2604(plan: object) -> RFRef599 | None:
    if type(plan) is not S2ContextPlan448 or not plan.strict_candidate_evidence or plan.rf is None:
        return None
    return RFRef599(plan.rf.timeframe,plan.rf.target_index)

TARGETS599["S2"] = _s2604


def _s3605(plan: object) -> RFRef599 | None:
    if type(plan) is not S3StrictPlan466:
        return None
    g = plan.scenario.geometry
    if type(g) is S3TPConfirmPlan464:
        p = g.confirmation
        return RFRef599(Timeframe.M15,p.target_index,p.source_event_id,p.revision_digest,
                        p.event_known_at_utc,p.bar_start_utc)
    if type(g) is S3ContextPlan454 and g.rf is not None:
        return RFRef599(g.rf.timeframe,g.rf.target_index)
    return None

TARGETS599["S3"] = _s3605


def _s5606(plan: object) -> RFRef599 | None:
    if type(plan) is not S5StrictPlan478:
        return None
    return RFRef599(Timeframe.M15,plan.scenario.geometry.target_index)

TARGETS599["S5"] = _s5606


def _s7607(plan: object) -> RFRef599 | None:
    if type(plan) is not S7StrictPlan491:
        return None
    g = plan.scenario.geometry
    return RFRef599(g.timeframe,g.target_index)

TARGETS599["S7"] = _s7607


def _s8608(plan: object) -> RFRef599 | None:
    if type(plan) is not S8StrictPlan498:
        return None
    g = plan.scenario.geometry.geometry
    return RFRef599(g.timeframe,g.target_index)

TARGETS599["S8"] = _s8608


def _b2611(plan: object) -> RFRef599 | None:
    if type(plan) is not B2StrictPlan526:
        return None
    g=plan.scenario.prior.prior.prior.prior.prior.prior
    return RFRef599(g.timeframe,g.target_index,g.event_id,g.event_revision,g.event_known_at_utc)

TARGETS599["B2"] = _b2611


def _b4612(plan: object) -> RFRef599 | None:
    if type(plan) is not B4StrictPlan548:
        return None
    g=plan.scenario.prior.prior.prior.prior.prior.prior
    return RFRef599(g.timeframe,g.target_index,g.event_id,g.event_revision,g.event_known_at_utc)

TARGETS599["B4"] = _b4612


def _b5613(plan: object) -> RFRef599 | None:
    if type(plan) is not B5StrictPlan561:
        return None
    g=plan.scenario.prior.prior.prior.prior.prior.prior.prior
    return RFRef599(g.timeframe,g.target_index,g.event_id,g.event_revision,g.event_known_at_utc)

TARGETS599["B5"] = _b5613


def _b8614(plan: object) -> RFRef599 | None:
    if type(plan) is not B8StrictPlan588:
        return None
    b=plan.scenario.prior.prior.prior.prior.prior.prior.prior.prior
    rf=b.prior.rf
    if rf is None:
        return None
    return RFRef599(rf.timeframe,rf.breakout_index,b.rf_event_id,b.rf_revision,b.rf_known_at_utc)

TARGETS599["B8"] = _b8614


def _s4615(plan: object) -> RFRef599 | None:
    if type(plan) is not S4StrictPlan472:
        return None
    g=plan.scenario.geometry
    return RFRef599(g.timeframe,g.target_index)

TARGETS599["S4"] = _s4615


def _s6616(plan: object) -> RFRef599 | None:
    if type(plan) is not S6StrictPlan485:
        return None
    g=plan.scenario.geometry.geometry
    return RFRef599(g.timeframe,g.target_index)

TARGETS599["S6"] = _s6616
