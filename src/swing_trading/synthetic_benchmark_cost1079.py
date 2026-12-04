"""Synthetic matched benchmark transaction-cost attribution, never real-market authority."""
from dataclasses import dataclass
from fractions import Fraction

from .synthetic_execution659 import SimulatedFill665, VenueTerms661, fill_cash667


@dataclass(frozen=True)
class FillCost1079:
    fill: SimulatedFill665
    gross: Fraction
    commission: Fraction
    tax: Fraction
    slippage: Fraction
    cash_delta: Fraction


def fill1079(fill: SimulatedFill665, terms: VenueTerms661, multiplier: Fraction) -> FillCost1079:
    if type(multiplier) is not Fraction or multiplier <= 0:
        raise ValueError("MST_1079_EXACT_POSITIVE_UNITS")
    cash = fill_cash667(fill,terms,fill.known_utc)
    return FillCost1079(fill,cash.gross*multiplier,cash.commission*multiplier,
                        cash.tax*multiplier,cash.slippage*multiplier,cash.cash_delta*multiplier)


from .synthetic_settled919 import Replay925
from .synthetic_shared_budget899 import _fills900
from .synthetic_shared_sale909 import lots909
from .vn_backtest_execution_fixture import VNAction


def buys1080(replay: Replay925) -> tuple[FillCost1079,...]:
    if type(replay) is not Replay925:
        raise ValueError("MST_1080_EXACT_REPLAY")
    budget = replay.plan.buys.budget
    rows = tuple(fill1079(f,r.terms,Fraction(r.unit_multiplier)) for f,r in _fills900(budget))
    cost = {(r.fill.order_id,r.fill.observation_id):-r.cash_delta for r in rows}
    lots = {l.key:l.cost for l in lots909(replay.plan.buys)}
    if len(cost)!=len(rows) or cost!=lots:
        raise ValueError("MST_1080_EXACT_ACQUISITION_COST")
    if any(r.fill.action is not VNAction.BUY or r.tax for r in rows):
        raise ValueError("MST_1080_EXACT_BUY_SIDE")
    return rows
