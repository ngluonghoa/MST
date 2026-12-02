"""§779–788 synthetic concurrent round-trip equity; no release or trade authority."""
from dataclasses import dataclass
from datetime import datetime
from .synthetic_concurrent_sell769 import ConcurrentRoundTrip777
from .synthetic_timeline719 import TimelineState725


def roundtrip_states779(trip: ConcurrentRoundTrip777) -> tuple[TimelineState725, ...]:
    if type(trip) is not ConcurrentRoundTrip777:
        raise ValueError("MST_779_EXACT_ROUND_TRIP")
    trip.__post_init__()
    states: tuple[TimelineState725, ...] = (
        *trip.buy.states, trip.buy.final, *trip.sell.states, trip.sell.final)
    if len(states) > 32768:
        raise ValueError("MST_779_BOUNDED_TRANSITIONS")
    if any(a.as_of > b.as_of for a,b in zip(states,states[1:])):
        raise ValueError("MST_779_CAUSAL_TRANSITIONS")
    return states

from .synthetic_concurrent759 import ordered_events763,event_key763
from .synthetic_concurrent_sell769 import ordered_sell_events772,event_key772


@dataclass(frozen=True)
class Transition780:
    ordinal: int
    at: datetime
    kind: str
    identity: str


def transition_keys780(trip: ConcurrentRoundTrip777) -> tuple[Transition780, ...]:
    states = roundtrip_states779(trip)
    buys = tuple((type(e).__name__,event_key763(e)[2]) for e in ordered_events763(trip.buy.plan))
    sales = tuple((type(e).__name__,event_key772(e)[2]) for e in ordered_sell_events772(trip.sell.evidence))
    labels = (("INITIAL",""),*buys,("BUY_CUTOFF",""),("FREEZE",""),*sales,("FINAL_CUTOFF",""))
    if len(labels) != len(states):
        raise ValueError("MST_780_EXACT_EVENT_STATE_CARDINALITY")
    return tuple(Transition780(i,s.as_of,k,v) for i,(s,(k,v)) in enumerate(zip(states,labels)))

from .synthetic_timeline719 import SnapshotMarks726,equity_at726
from .synthetic_portfolio_actions689 import EquityPoint697


@dataclass(frozen=True)
class RoundTripMarks781:
    trip: ConcurrentRoundTrip777
    observations: tuple[SnapshotMarks726, ...]

    def __post_init__(self) -> None:
        self.points()

    def points(self) -> tuple[EquityPoint697, ...]:
        states = roundtrip_states779(self.trip)
        if type(self.observations) is not tuple or len(self.observations)!=len(states):
            raise ValueError("MST_781_COMPLETE_TRANSITION_MARKS")
        points = []
        for i,(state,obs) in enumerate(zip(states,self.observations)):
            if type(obs) is not SnapshotMarks726 or obs.ordinal!=i:
                raise ValueError("MST_781_EXACT_MARK_ORDINAL")
            points.append(equity_at726(state,obs))
        return tuple(points)

from .synthetic_portfolio_actions689 import Mark695


def mark_revisions782(evidence: RoundTripMarks781) -> tuple[Mark695, ...]:
    if type(evidence) is not RoundTripMarks781:
        raise ValueError("MST_782_EXACT_MARK_HISTORY")
    evidence.__post_init__()
    revisions: dict[tuple[str,str,str],Mark695] = {}
    for obs in evidence.observations:
        for mark in obs.marks:
            key = mark.instrument_id,mark.venue,mark.revision
            if revisions.setdefault(key,mark)!=mark:
                raise ValueError("MST_782_MARK_REVISION_REWRITE")
    return tuple(revisions[k] for k in sorted(revisions))

from fractions import Fraction
from .synthetic_portfolio669 import PortfolioState674
from .synthetic_portfolio_actions689 import marked_value696


@dataclass(frozen=True)
class EquityRow783:
    transition: Transition780
    settled_cash: Fraction
    reserved_cash: Fraction
    available_cash: Fraction
    receivables: Fraction
    marked_holdings: Fraction
    equity: Fraction
    total_risk: Fraction


def _row783(key: Transition780,state: TimelineState725,point: EquityPoint697) -> EquityRow783:
    reserved = state.cash_reserved if isinstance(state,PortfolioState674) else state.base.cash_reserved
    settled = point.settled_cash
    receivables = point.receivables
    holdings = marked_value696(point.state.actions,point.marks,point.cutoff,point.max_age_seconds)
    if settled-reserved!=state.available_cash or settled+receivables+holdings!=point.equity:
        raise ValueError("MST_783_EXACT_EQUITY_CASH_CONSERVATION")
    return EquityRow783(key,settled,reserved,state.available_cash,receivables,holdings,point.equity,state.total_risk)


def equity_rows783(evidence: RoundTripMarks781) -> tuple[EquityRow783, ...]:
    mark_revisions782(evidence)
    keys = transition_keys780(evidence.trip)
    states = roundtrip_states779(evidence.trip)
    return tuple(_row783(k,s,p) for k,s,p in zip(keys,states,evidence.points()))
