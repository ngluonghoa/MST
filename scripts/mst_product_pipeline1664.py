"""Owner-approved product orchestration (P4/P5, source contract 05 §§2–4,17–18).
Existing V1.2 source and engine components remain authoritative.
No source grant, production schedule, cache write or live trade authority.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from hashlib import sha256
import json
from html import escape

from scripts.mst_product_watchlist1654 import (
    _get_json, _sheet_version, _SHEETS, _ID, read_private_watchlist,
    WatchlistContractError, plan_watchlist_work, WatchlistWork,
)
from scripts.mst_product_backtest1662 import PinnedBacktestSource, BacktestSourceDenied
from swing_trading.market_data import Timeframe, InstrumentClass
from swing_trading.private_multitf_readiness import (
    BASELINE_CORE_TF, BaselineResolvedInputs, PrivateMultiTfDenied,
)
from swing_trading.replay_batch import replay_frame


def _grid_scope(session, sheet_id):
    response = _get_json(session, _SHEETS + sheet_id, {
        "fields": "spreadsheetId,sheets(properties(title,sheetType,gridProperties(rowCount,columnCount))"})
    sheets = response.get("sheets")
    if response.get("spreadsheetId") != sheet_id or type(sheets) is not list:
        raise WatchlistContractError("watchlist spreadsheet metadata mismatch")
    matches = [s["properties"] for s in sheets if type(s) is dict
               and type(s.get("properties")) is dict and s["properties"].get("title") == "Watchlist"]
    if len(matches) != 1:
        raise WatchlistContractError("exact watchlist grid required")
    p = matches[0]
    g = p.get("gridProperties")
    if (p.get("sheetType") != "GRID" or type(g) is not dict
            or type(g.get("rowCount")) is not int or g["rowCount"] != 1200
            or type(g.get("columnCount")) is not int or g["columnCount"] != 3):
        raise WatchlistContractError("watchlist grid changed; no truncated collection")
    return (g["rowCount"], g["columnCount"])


def read_complete_watchlist(session, *, sheet_id, parent_id, confirm):
    """Bind complete grid and values to one Drive version before planning work."""
    if confirm != "READ_WATCHLIST_ONLY" or any(type(v) is not str or not _ID.fullmatch(v)
                                              for v in (sheet_id, parent_id)):
        raise WatchlistContractError("explicit private watchlist read required")
    version = _sheet_version(session, sheet_id, parent_id)
    scope = _grid_scope(session, sheet_id)
    result = read_private_watchlist(session, sheet_id=sheet_id, parent_id=parent_id, confirm=confirm)
    if (_grid_scope(session, sheet_id) != scope
            or _sheet_version(session, sheet_id, parent_id) != version
            or result.source_revision != "drive-" + version):
        raise WatchlistContractError("watchlist grid or version drift")
    return result
