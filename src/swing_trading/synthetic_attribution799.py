"""§799–808 synthetic observed mark attribution; no release or trade authority."""
from dataclasses import dataclass
from fractions import Fraction
from .synthetic_portfolio_actions689 import EquityPoint697
from .synthetic_roundtrip779 import RoundTripMarks781, mark_revisions782, equity_rows783


@dataclass(frozen=True)
class LotMark799:
    lot_id: str
    instrument_id: str
    venue: str
    shares: int
    units: Fraction
    price: Fraction
    cost_basis: Fraction
    value: Fraction


def _lots799(point: EquityPoint697) -> tuple[LotMark799, ...]:
    marks = {(m.instrument_id,m.venue):m.price for m in point.marks}
    rows = []
    for holding in point.state.actions.holdings:
        price = marks[(holding.instrument_id,holding.venue)]
        units = holding.shares * holding.unit_multiplier
        rows.append(LotMark799(holding.lot_id,holding.instrument_id,holding.venue,
                               holding.shares,units,price,holding.cost_basis,units*price))
    if len({r.lot_id for r in rows})!=len(rows):
        raise ValueError("MST_799_UNIQUE_HELD_LOTS")
    if sum((r.value for r in rows),Fraction(0))!=point.equity-point.settled_cash-point.receivables:
        raise ValueError("MST_799_EXACT_MARKED_VALUE")
    return tuple(sorted(rows,key=lambda r:r.lot_id))


def lot_marks799(evidence: RoundTripMarks781) -> tuple[tuple[LotMark799, ...], ...]:
    mark_revisions782(evidence)
    return tuple(_lots799(p) for p in evidence.points())

@dataclass(frozen=True)
class InstrumentMark800:
    instrument_id: str
    venue: str
    shares: int
    units: Fraction
    price: Fraction
    cost_basis: Fraction
    value: Fraction
    unrealized_change: Fraction


def _instrument800(lots: list[LotMark799]) -> InstrumentMark800:
    first = lots[0]
    units = sum((r.units for r in lots),Fraction(0))
    cost = sum((r.cost_basis for r in lots),Fraction(0))
    value = sum((r.value for r in lots),Fraction(0))
    if value!=units*first.price:
        raise ValueError("MST_800_EXACT_INSTRUMENT_VALUE")
    return InstrumentMark800(first.instrument_id,first.venue,sum(r.shares for r in lots),
                             units,first.price,cost,value,value-cost)


def _instruments800(lots: tuple[LotMark799, ...]) -> tuple[InstrumentMark800, ...]:
    groups: dict[tuple[str,str],list[LotMark799]] = {}
    for lot in lots:
        groups.setdefault((lot.instrument_id,lot.venue),[]).append(lot)
    return tuple(_instrument800(groups[k]) for k in sorted(groups))


def instrument_marks800(evidence: RoundTripMarks781) -> tuple[tuple[InstrumentMark800, ...], ...]:
    return tuple(_instruments800(row) for row in lot_marks799(evidence))

from .synthetic_roundtrip779 import EquityRow783


@dataclass(frozen=True)
class Allocation801:
    ordinal: int
    available: Fraction
    reserved: Fraction
    receivables: Fraction
    instruments: tuple[tuple[str,str,Fraction], ...]


def _allocation801(row: EquityRow783, marks: tuple[InstrumentMark800, ...]) -> Allocation801:
    if row.equity<=0:
        raise ValueError("MST_801_POSITIVE_OBSERVED_EQUITY")
    weights = tuple((m.instrument_id,m.venue,m.value/row.equity) for m in marks)
    available,reserved,receivables = (v/row.equity for v in
                                      (row.available_cash,row.reserved_cash,row.receivables))
    if available+reserved+receivables+sum((w for _,_,w in weights),Fraction(0))!=1:
        raise ValueError("MST_801_EXACT_ALLOCATION_SUM")
    return Allocation801(row.transition.ordinal,available,reserved,receivables,weights)


def allocations801(evidence: RoundTripMarks781) -> tuple[Allocation801, ...]:
    return tuple(_allocation801(r,m) for r,m in zip(equity_rows783(evidence),instrument_marks800(evidence)))

@dataclass(frozen=True)
class EquityDelta802:
    ordinal: int
    settled_cash: Fraction
    receivables: Fraction
    marked_holdings: Fraction
    equity: Fraction


def _equity_delta802(before: EquityRow783, after: EquityRow783) -> EquityDelta802:
    cash = after.settled_cash-before.settled_cash
    receivables = after.receivables-before.receivables
    holdings = after.marked_holdings-before.marked_holdings
    equity = after.equity-before.equity
    if cash+receivables+holdings!=equity:
        raise ValueError("MST_802_EXACT_DELTA_CONSERVATION")
    return EquityDelta802(after.transition.ordinal,cash,receivables,holdings,equity)


def equity_deltas802(evidence: RoundTripMarks781) -> tuple[EquityDelta802, ...]:
    rows = equity_rows783(evidence)
    return tuple(_equity_delta802(a,b) for a,b in zip(rows,rows[1:]))

@dataclass(frozen=True)
class InstrumentMovement803:
    instrument_id: str
    venue: str
    quantity_change_at_mark: Fraction
    repricing_change: Fraction
    value_change: Fraction


def _movement803(key: tuple[str,str], before: InstrumentMark800 | None,
                 after: InstrumentMark800 | None) -> InstrumentMovement803:
    if before is None:
        if after is None:
            raise ValueError("MST_803_MISSING_INSTRUMENT")
        return InstrumentMovement803(*key,after.value,Fraction(0),after.value)
    if after is None:
        return InstrumentMovement803(*key,-before.value,Fraction(0),-before.value)
    quantity = (after.units-before.units)*before.price
    repricing = after.units*(after.price-before.price)
    change = after.value-before.value
    if quantity+repricing!=change:
        raise ValueError("MST_803_EXACT_MARK_DECOMPOSITION")
    return InstrumentMovement803(*key,quantity,repricing,change)


def _movements803(before: tuple[InstrumentMark800,...],
                  after: tuple[InstrumentMark800,...]) -> tuple[InstrumentMovement803,...]:
    old = {(r.instrument_id,r.venue):r for r in before}
    new = {(r.instrument_id,r.venue):r for r in after}
    return tuple(_movement803(k,old.get(k),new.get(k)) for k in sorted(old.keys() | new.keys()))


def instrument_movements803(evidence: RoundTripMarks781) -> tuple[tuple[InstrumentMovement803,...], ...]:
    marks = instrument_marks800(evidence)
    return tuple(_movements803(a,b) for a,b in zip(marks,marks[1:]))

@dataclass(frozen=True)
class EquityAttribution804:
    ordinal: int
    repricing: Fraction
    quantity_at_mark: Fraction
    settled_cash_change: Fraction
    receivables_change: Fraction
    non_repricing: Fraction
    total_change: Fraction


def _attribution804(delta: EquityDelta802, moves: tuple[InstrumentMovement803,...]) -> EquityAttribution804:
    quantity = sum((m.quantity_change_at_mark for m in moves),Fraction(0))
    repricing = sum((m.repricing_change for m in moves),Fraction(0))
    other = delta.settled_cash+delta.receivables+quantity
    if quantity+repricing!=delta.marked_holdings or other+repricing!=delta.equity:
        raise ValueError("MST_804_EXACT_OBSERVED_ATTRIBUTION")
    return EquityAttribution804(delta.ordinal,repricing,quantity,delta.settled_cash,
                                delta.receivables,other,delta.equity)


def equity_attribution804(evidence: RoundTripMarks781) -> tuple[EquityAttribution804,...]:
    return tuple(_attribution804(d,m) for d,m in
                 zip(equity_deltas802(evidence),instrument_movements803(evidence)))

@dataclass(frozen=True)
class Concentration805:
    instrument_id: str
    venue: str
    ordinal: int
    weight: Fraction


def concentration_peaks805(evidence: RoundTripMarks781) -> tuple[Concentration805,...]:
    peaks: dict[tuple[str,str],Concentration805] = {}
    for row in allocations801(evidence):
        for instrument,venue,weight in row.instruments:
            key = instrument,venue
            old = peaks.get(key)
            if old is None or weight>old.weight:
                peaks[key] = Concentration805(instrument,venue,row.ordinal,weight)
    return tuple(peaks[k] for k in sorted(peaks))

def concentration_breaches806(evidence: RoundTripMarks781, limit: Fraction) -> tuple[Concentration805,...]:
    if type(limit) is not Fraction or not 0<limit<=1:
        raise ValueError("MST_806_EXPLICIT_EXACT_CONCENTRATION_LIMIT")
    return tuple(Concentration805(i,v,row.ordinal,w) for row in allocations801(evidence)
                 for i,v,w in row.instruments if w>limit)

from datetime import timedelta
from .synthetic_roundtrip779 import transition_keys780


@dataclass(frozen=True)
class MarkLag807:
    ordinal: int
    instrument_id: str
    venue: str
    revision: str
    event_age_seconds: Fraction
    knowledge_latency_seconds: Fraction


def _seconds807(value: timedelta) -> Fraction:
    return Fraction(value.days*86400+value.seconds)+Fraction(value.microseconds,1000000)


def mark_lags807(evidence: RoundTripMarks781) -> tuple[MarkLag807,...]:
    mark_revisions782(evidence)
    keys = transition_keys780(evidence.trip)
    return tuple(MarkLag807(k.ordinal,m.instrument_id,m.venue,m.revision,
                            _seconds807(k.at-m.event_utc),_seconds807(m.known_utc-m.event_utc))
                 for k,obs in zip(keys,evidence.observations)
                 for m in sorted(obs.marks,key=lambda x:(x.instrument_id,x.venue)))

from dataclasses import asdict
from hashlib import sha256
import json
from .synthetic_portfolio669 import _encode678
from .synthetic_roundtrip779 import marked_round_trip788


@dataclass(frozen=True)
class AttributionReport808:
    roundtrip_digest: str
    limit: Fraction
    allocations: tuple[Allocation801,...]
    changes: tuple[EquityAttribution804,...]
    peaks: tuple[Concentration805,...]
    breaches: tuple[Concentration805,...]
    mark_lags: tuple[MarkLag807,...]
    digest: str
    scope: str = "SYNTHETIC_OBSERVED_MARK_ATTRIBUTION_ONLY"
    convention: str = "PRIOR_MARK_QUANTITY_CURRENT_UNITS_REPRICING_NO_FILL_PNL"
    decision: str = "NO_TRADE"
    validated_backtest: bool = False


def attribution_report808(evidence: RoundTripMarks781, limit: Fraction) -> AttributionReport808:
    breaches = concentration_breaches806(evidence,limit)
    trip = marked_round_trip788(evidence)
    payload = json.dumps((asdict(evidence),limit),default=_encode678,sort_keys=True,separators=(",",":"))
    return AttributionReport808(trip.digest,limit,allocations801(evidence),equity_attribution804(evidence),
                                 concentration_peaks805(evidence),breaches,mark_lags807(evidence),
                                 sha256(payload.encode("utf-8")).hexdigest())
