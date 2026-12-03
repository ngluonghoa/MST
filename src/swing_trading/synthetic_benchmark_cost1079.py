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
