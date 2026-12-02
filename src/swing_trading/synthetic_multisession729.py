"""§729–738 synthetic multi-session buy matching; no market or execution authority."""
from dataclasses import asdict, dataclass, replace
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
import json
from .replay import require_utc
from .synthetic_execution659 import (
    OrderIntent660, VenueTerms661, SessionWindow662, Liquidity663,
    SimulatedFill665, Terminal666, Lifecycle666, OrderState666,
    _eligible664, simulate_fill665, reconcile_order666, _identifier,
)
from .synthetic_portfolio669 import PortfolioState674, BuyProof669, apply_buy676, release_order677, _encode678
from .vn_backtest_execution_fixture import VNAction


@dataclass(frozen=True)
class SessionEvidence729:
    session: SessionWindow662
    terms: VenueTerms661
    observations: tuple[Liquidity663, ...]
    observed_through: datetime
    revision: str

    def __post_init__(self) -> None:
        require_utc(self.observed_through)
        if type(self.session) is not SessionWindow662 or type(self.terms) is not VenueTerms661:
            raise ValueError("MST_729_TYPED_SESSION_TERMS")
        if not _identifier(self.revision) or self.session.venue != self.terms.venue:
            raise ValueError("MST_729_EXACT_SESSION_SCOPE")
        self.session.__post_init__()
        self.terms.__post_init__()
        if not self.session.opened_utc <= self.observed_through <= self.session.closed_utc:
            raise ValueError("MST_729_EXPLICIT_COVERAGE_CLOCK")
        _observations729(self)


def _observations729(e: SessionEvidence729) -> None:
    if type(e.observations) is not tuple or len(e.observations) > 4096:
        raise ValueError("MST_729_BOUNDED_OBSERVATIONS")
    seen: set[str] = set()
    for q in e.observations:
        if type(q) is not Liquidity663:
            raise ValueError("MST_729_TYPED_OBSERVATION")
        q.__post_init__()
        if q.observation_id in seen or (q.venue,q.session_index) != (e.session.venue,e.session.session_index):
            raise ValueError("MST_729_UNIQUE_SESSION_OBSERVATION")
        if not e.session.opened_utc <= q.event_utc < e.session.closed_utc or q.known_utc > e.observed_through:
            raise ValueError("MST_729_CAUSAL_COVERAGE")
        seen.add(q.observation_id)


@dataclass(frozen=True)
class BuySchedule730:
    order: OrderIntent660
    cutoff: datetime
    calendar_revision: str
    sessions: tuple[SessionEvidence729, ...]
    complete_fixture_inventory: bool

    def __post_init__(self) -> None:
        require_utc(self.cutoff)
        if type(self.order) is not OrderIntent660 or self.order.action is not VNAction.BUY:
            raise ValueError("MST_730_BUY_ORDER_SCOPE")
        self.order.__post_init__()
        if not _identifier(self.calendar_revision) or self.cutoff < self.order.submitted_utc:
            raise ValueError("MST_730_EXPLICIT_CALENDAR_CUTOFF")
        if self.complete_fixture_inventory is not True:
            raise ValueError("MST_730_DECLARED_COMPLETE_FIXTURE")
        if type(self.sessions) is not tuple or len(self.sessions) > 4096:
            raise ValueError("MST_730_BOUNDED_SESSIONS")
        _schedule730(self.order,self.cutoff,self.calendar_revision,self.sessions)


def _schedule730(order: OrderIntent660, cutoff: datetime, calendar_revision: str,
                 sessions: tuple[SessionEvidence729, ...]) -> None:
    horizon = min(cutoff,order.expires_utc)
    previous: SessionWindow662 | None = None
    seen: set[str] = set()
    for e in sessions:
        if type(e) is not SessionEvidence729:
            raise ValueError("MST_730_TYPED_SESSION_EVIDENCE")
        e.__post_init__()
        s = e.session
        if (s.venue,s.calendar_revision) != (order.venue,calendar_revision):
            raise ValueError("MST_730_EXACT_CALENDAR_SCOPE")
        if not s.opened_utc <= horizon or s.closed_utc <= order.submitted_utc:
            raise ValueError("MST_730_SESSION_OUTSIDE_ORDER_HORIZON")
        if e.observed_through != min(s.closed_utc,horizon):
            raise ValueError("MST_730_INCOMPLETE_SESSION_COVERAGE")
        if previous is not None and (s.opened_utc < previous.closed_utc or s.session_index != previous.session_index+1):
            raise ValueError("MST_730_ORDERED_CONSECUTIVE_SESSIONS")
        ids = {q.observation_id for q in e.observations}
        if seen & ids:
            raise ValueError("MST_730_REUSED_GLOBAL_OBSERVATION")
        seen.update(ids)
        previous = s


def _candidates731(order: OrderIntent660, sessions: tuple[SessionEvidence729, ...]) -> tuple[tuple[SessionEvidence729,Liquidity663], ...]:
    result = []
    for e in sessions:
        for q in e.observations:
            if not _eligible664(order,e.terms,e.session,q,e.observed_through):
                continue
            if q.known_utc != q.event_utc:
                raise ValueError("MST_731_DELAYED_EXECUTABLE_OBSERVATION")
            result.append((e,q))
    result.sort(key=lambda item:item[1].event_utc)
    if any(a[1].event_utc == b[1].event_utc for a,b in zip(result,result[1:])):
        raise ValueError("MST_731_AMBIGUOUS_EXECUTABLE_TIMESTAMP")
    return tuple(result)


def candidates731(schedule: BuySchedule730) -> tuple[Liquidity663, ...]:
    if type(schedule) is not BuySchedule730:
        raise ValueError("MST_731_EXACT_SCHEDULE")
    schedule.__post_init__()
    return tuple(q for _,q in _candidates731(schedule.order,schedule.sessions))


@dataclass(frozen=True)
class MatchStep732:
    order: OrderIntent660
    evidence: SessionEvidence729
    observation: Liquidity663
    remaining: int
    fill: SimulatedFill665

    def __post_init__(self) -> None:
        if type(self.order) is not OrderIntent660 or self.order.action is not VNAction.BUY:
            raise ValueError("MST_732_BUY_MATCH_ONLY")
        if type(self.evidence) is not SessionEvidence729 or type(self.observation) is not Liquidity663:
            raise ValueError("MST_732_EXACT_OBSERVATION_EVIDENCE")
        if self.observation not in self.evidence.observations or self.observation.known_utc != self.observation.event_utc:
            raise ValueError("MST_732_CAUSAL_OBSERVATION_MEMBERSHIP")
        q, e = self.observation, self.evidence
        actual = simulate_fill665(self.order,e.terms,e.session,(q,),q.event_utc,
                                  remaining=self.remaining,complete_inventory=True)
        if type(self.fill) is not SimulatedFill665 or actual != self.fill:
            raise ValueError("MST_732_EXACT_RECOMPUTED_FILL")


def replay_steps733(schedule: BuySchedule730, *, before: datetime | None = None) -> tuple[MatchStep732, ...]:
    if type(schedule) is not BuySchedule730:
        raise ValueError("MST_733_EXACT_SCHEDULE")
    schedule.__post_init__()
    if before is not None:
        require_utc(before)
        if not schedule.order.submitted_utc <= before <= schedule.cutoff:
            raise ValueError("MST_733_EXPLICIT_STOP_CLOCK")
    remaining = schedule.order.shares
    steps = []
    for e,q in _candidates731(schedule.order,schedule.sessions):
        if not remaining or (before is not None and q.event_utc >= before):
            break
        fill = simulate_fill665(schedule.order,e.terms,e.session,(q,),q.event_utc,
                                 remaining=remaining,complete_inventory=True)
        if fill is None:
            raise ValueError("MST_733_ELIGIBLE_MATCH_INCONSISTENT")
        steps.append(MatchStep732(schedule.order,e,q,remaining,fill))
        remaining -= fill.shares
    return tuple(steps)


def _terminal_clock734(schedule: BuySchedule730, terminal: Terminal666 | None) -> datetime | None:
    if terminal is None:
        return None
    if type(terminal) is not Terminal666:
        raise ValueError("MST_734_EXACT_TERMINAL")
    terminal.__post_init__()
    if terminal.order_id != schedule.order.order_id or terminal.known_utc > schedule.cutoff:
        raise ValueError("MST_734_CAUSAL_TERMINAL_SCOPE")
    if not schedule.order.submitted_utc <= terminal.event_utc < schedule.order.expires_utc:
        raise ValueError("MST_734_TERMINAL_OUTSIDE_ORDER")
    return terminal.event_utc


def resolve734(schedule: BuySchedule730, terminal: Terminal666 | None = None) -> tuple[tuple[MatchStep732,...],OrderState666]:
    if type(schedule) is not BuySchedule730:
        raise ValueError("MST_734_EXACT_SCHEDULE")
    before = _terminal_clock734(schedule,terminal)
    steps = replay_steps733(schedule,before=before)
    status = reconcile_order666(schedule.order,tuple(s.fill for s in steps),schedule.cutoff,terminal=terminal)
    return steps,status


@dataclass(frozen=True)
class MultiSessionResult735:
    schedule: BuySchedule730
    terminal: Terminal666 | None
    steps: tuple[MatchStep732, ...]
    state: OrderState666

    def __post_init__(self) -> None:
        expected_steps,expected_state = resolve734(self.schedule,self.terminal)
        if type(self.steps) is not tuple or self.steps != expected_steps:
            raise ValueError("MST_735_EXACT_MATCH_SEQUENCE")
        if type(self.state) is not OrderState666 or self.state != expected_state:
            raise ValueError("MST_735_EXACT_LIFECYCLE_RESULT")


def multi_session735(schedule: BuySchedule730, terminal: Terminal666 | None = None) -> MultiSessionResult735:
    steps,state = resolve734(schedule,terminal)
    return MultiSessionResult735(schedule,terminal,steps,state)


def buy_proofs736(result: MultiSessionResult735) -> tuple[BuyProof669, ...]:
    if type(result) is not MultiSessionResult735:
        raise ValueError("MST_736_EXACT_SESSION_RESULT")
    result.__post_init__()
    return tuple(BuyProof669(s.order,s.evidence.terms,s.evidence.session,(s.observation,),
                             s.observation.event_utc,s.remaining,True,s.fill)
                 for s in result.steps)


def apply_reserved_buy737(state: PortfolioState674, result: MultiSessionResult735) -> PortfolioState674:
    if type(state) is not PortfolioState674 or type(result) is not MultiSessionResult735:
        raise ValueError("MST_737_EXACT_STATE_RESULT")
    state.__post_init__()
    order = result.schedule.order
    if state.as_of != order.submitted_utc or len(state.reservations) != 1:
        raise ValueError("MST_737_ISOLATED_INITIAL_RESERVATION")
    r = state.reservations[0]
    if r.risk.order != order or r.remaining != order.shares:
        raise ValueError("MST_737_EXACT_FULL_INITIAL_RESERVATION")
    for proof in buy_proofs736(result):
        state = apply_buy676(state,proof)
    status = result.state.state
    if status in (Lifecycle666.CANCELLED,Lifecycle666.REJECTED,Lifecycle666.EXPIRED):
        state = release_order677(state,order.order_id,result.schedule.cutoff,terminal=result.terminal)
    return replace(state,as_of=result.schedule.cutoff)


@dataclass(frozen=True)
class MultiSessionReport738:
    filled_shares: int
    remaining_shares: int
    state: Lifecycle666
    gross_cash_spent: Fraction
    reserved_cash: Fraction
    available_cash: Fraction
    total_risk: Fraction
    digest: str
    scope: str = "SYNTHETIC_ISOLATED_BUY_DECLARED_SESSION_INVENTORY"
    validated_backtest: bool = False
    decision: str = "NO_TRADE"


def report738(initial: PortfolioState674, result: MultiSessionResult735) -> MultiSessionReport738:
    final = apply_reserved_buy737(initial,result)
    spent = initial.cash-final.cash
    evidence = {"initial":asdict(initial),"result":asdict(result),"final":asdict(final)}
    encoded = json.dumps(evidence,default=_encode678,sort_keys=True,separators=(",",":"))
    return MultiSessionReport738(result.state.filled,result.state.remaining,result.state.state,
                                 spent,final.cash_reserved,final.available_cash,final.total_risk,
                                 sha256(encoded.encode("utf-8")).hexdigest())
