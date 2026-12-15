"""Pinned V1.2 candle history adapter to the existing causal replay harness.
Source evidence claims must be independently verified by the data owner.
No returns, strategy promotion, fills or trading authority.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
import json

from swing_trading.causal import CausalMarketEvent
from swing_trading.market_data import MarketBarKey, PriceBasis
from swing_trading.replay_batch import replay_frame
from swing_trading.source_quality import CanonicalCandleV12


class BacktestSourceDenied(ValueError):
    pass


def _utc(value: datetime) -> datetime:
    if type(value) is not datetime or value.tzinfo is not timezone.utc:
        raise BacktestSourceDenied("explicit UTC replay cutoff required")
    return value


def _hash(parts: list) -> str:
    return sha256(json.dumps(parts, ensure_ascii=True, separators=(",", ":")).encode("ascii")).hexdigest()


def _event(row: CanonicalCandleV12) -> CausalMarketEvent:
    k = row.market_bar_key
    r = row.observation_revision
    event_id = _hash([row.observation_key.project_id, row.observation_key.provider_id,
                      k.instrument_id, k.exchange, k.instrument_class.value, k.timeframe.value,
                      k.session_period_id, k.bar_start_utc.isoformat(), k.price_basis.value,
                      k.calendar_version, k.aggregation_policy_version])
    rev_id = _hash([row.observation_key.source_stream_id, row.provenance.source_snapshot_id,
                    r.source_revision_or_payload_digest, r.adjustment_revision, r.ingestion_revision,
                    row.raw_digest_sha256, row.normalized_digest_sha256])
    known = max(row.bar_end_utc, r.first_known_time_utc, row.retrieved_at_utc, row.verified_at_utc)
    return CausalMarketEvent(event_id, rev_id, row.bar_end_utc, known, row)


@dataclass(frozen=True)
class SourceReplayFrame:
    cutoff: datetime
    events: tuple[CausalMarketEvent, ...]
    blocked: tuple[tuple[MarketBarKey, str], ...]


@dataclass(frozen=True)
class PinnedBacktestSource:
    provider: str
    instrument_id: str
    exchange: str
    price_basis: PriceBasis
    source_snapshot_ids: tuple[str, ...]
    keys: tuple[MarketBarKey, ...]
    rows: tuple[CanonicalCandleV12, ...]

    def __post_init__(self) -> None:
        if (not all(type(v) is str and bool(v) for v in (self.provider, self.instrument_id, self.exchange))
                or self.price_basis not in (PriceBasis.RAW, PriceBasis.ADJUSTED)
                or type(self.source_snapshot_ids) is not tuple
                or not 1 <= len(self.source_snapshot_ids) <= 3072
                or any(type(v) is not str or not v for v in self.source_snapshot_ids)
                or len(set(self.source_snapshot_ids)) != len(self.source_snapshot_ids)
                or type(self.keys) is not tuple or not 1 <= len(self.keys) <= 3072
                or type(self.rows) is not tuple or len(self.rows) > 12288):
            raise BacktestSourceDenied("bounded pinned replay source required")
        for key in self.keys:
            if (type(key) is not MarketBarKey or key.instrument_id != self.instrument_id
                    or key.exchange != self.exchange or key.price_basis is not self.price_basis):
                raise BacktestSourceDenied("mixed replay key scope")
        if len(set(self.keys)) != len(self.keys):
            raise BacktestSourceDenied("duplicate requested key")
        keys = set(self.keys)
        for row in self.rows:
            if (type(row) is not CanonicalCandleV12 or row.market_bar_key not in keys
                    or row.observation_key.project_id != "MST"
                    or row.observation_key.provider_id != self.provider
                    or row.provenance.source_snapshot_id not in self.source_snapshot_ids):
                raise BacktestSourceDenied("mixed provider or unpinned snapshot")

    def frame(self, cutoff: datetime) -> SourceReplayFrame:
        cutoff = _utc(cutoff)
        # Future requested keys are not revealed to the caller at earlier cuts.
        keys = tuple(k for k in self.keys if k.bar_start_utc <= cutoff)
        key_set = set(keys)
        frame = replay_frame(keys, tuple(r for r in self.rows if r.market_bar_key in key_set), cutoff)
        events, blocked = [], []
        for item in frame.bars:
            resolved = item.resolution
            if item.source_prerequisites_at(cutoff):
                events.append(_event(resolved.selected))
            else:
                reason = resolved.reason if resolved.selected is None else "SOURCE_PREREQUISITES_UNVERIFIED"
                blocked.append((resolved.market_bar_key, reason))
        return SourceReplayFrame(cutoff, tuple(sorted(events, key=lambda e: (
            e.first_known_time_utc, e.event_time_utc, e.event_id, e.revision_id))), tuple(blocked))

    def available_events(self, as_of_utc: datetime) -> tuple[CausalMarketEvent, ...]:
        """MarketDataPort; refuse silent omission of requested historical gaps."""
        frame = self.frame(as_of_utc)
        if frame.blocked:
            raise BacktestSourceDenied("historical source frame incomplete")
        return frame.events
