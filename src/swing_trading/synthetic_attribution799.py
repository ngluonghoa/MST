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
