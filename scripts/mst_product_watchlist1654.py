"""Product Watchlist control plane, owner-approved 2026-11-11.
Reads bounded private Sheet snapshots; no schedule, provider or cache write.
A Drive version is an observed revision, not independent signed highwater.
"""
from __future__ import annotations

from dataclasses import dataclass
import re

from scripts.mst_dynamic_watchlist_contract_lab import (
    FrozenWatchlist, RefreshPlan, WatchSecurity, WatchlistContractError,
    SHEET_HEADERS, freeze_sheet_values, plan_incremental_refresh,
)

WATCHLIST_RANGE = "Watchlist!A1:C1200"
MAX_GRID_ROWS = 1200


def decode_watchlist_values(reply: dict, *, revision: str, generation: int) -> FrozenWatchlist:
    """Consume the actual Sheets values API row shape, including an empty roster."""
    if (type(reply) is not dict or reply.get("range") != WATCHLIST_RANGE
            or reply.get("majorDimension") != "ROWS"):
        raise WatchlistContractError("watchlist range mismatch")
    values = reply.get("values")
    if (type(values) is not list or not 1 <= len(values) <= MAX_GRID_ROWS
            or values[0] != list(SHEET_HEADERS)):
        raise WatchlistContractError("watchlist sheet schema mismatch")
    rows = []
    for row in values[1:]:
        if type(row) is not list or len(row) > 3:
            raise WatchlistContractError("watchlist row shape invalid")
        if not row or all(type(v) is str and not v.strip() for v in row):
            continue
        if len(row) != 3:
            raise WatchlistContractError("watchlist incomplete row")
        symbol, venue, enabled = row
        if type(symbol) is not str or type(venue) is not str:
            raise WatchlistContractError("watchlist text identity required")
        if type(enabled) is bool:
            enabled = "TRUE" if enabled else "FALSE"
        if type(enabled) is not str:
            raise WatchlistContractError("watchlist explicit enabled required")
        rows.append([symbol, venue, enabled])
    return freeze_sheet_values(headers=SHEET_HEADERS, rows=rows,
                               source_revision=revision, generation=generation)
