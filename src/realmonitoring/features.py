from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from datetime import datetime, timedelta
from math import asin, cos, radians, sin, sqrt
from statistics import mean, pstdev
from typing import Deque, Dict, Tuple

from .types import FeatureVector, Transaction

_EPSILON = 1e-6
_EARTH_RADIUS_KM = 6371.0
_IMPOSSIBLE_TRAVEL_THRESHOLD_KMH = 900.0


@dataclass(slots=True)
class _CardState:
    recent_tx: Deque[Tuple[datetime, float]]
    amount_30d: Deque[Tuple[datetime, float]]
    last_location: Tuple[float, float, datetime] | None = None


class FeatureEngineer:
    """Computes online behavioral features from streaming transactions."""

    def __init__(self) -> None:
        self._state: Dict[str, _CardState] = {}

    def compute(self, tx: Transaction) -> FeatureVector:
        state = self._state.setdefault(
            tx.card_id,
            _CardState(recent_tx=deque(), amount_30d=deque()),
        )

        self._evict_old(state, tx.timestamp)

        tx_count_5m = len(state.recent_tx)
        amount_sum_5m = sum(amount for _, amount in state.recent_tx)

        impossible_travel, speed_kmh = self._compute_travel_anomaly(state.last_location, tx)

        amount_history = [amount for _, amount in state.amount_30d]
        avg_30d = mean(amount_history) if amount_history else tx.amount
        std_30d = pstdev(amount_history) if len(amount_history) > 1 else 0.0

        amount_zscore = (tx.amount - avg_30d) / (std_30d + _EPSILON)
        amount_ratio = tx.amount / (avg_30d + _EPSILON)

        state.recent_tx.append((tx.timestamp, tx.amount))
        state.amount_30d.append((tx.timestamp, tx.amount))
        state.last_location = (tx.latitude, tx.longitude, tx.timestamp)

        return FeatureVector(
            tx_count_5m=tx_count_5m,
            amount_sum_5m=amount_sum_5m,
            impossible_travel=impossible_travel,
            travel_speed_kmh=speed_kmh,
            amount_zscore_30d=amount_zscore,
            amount_ratio_to_avg_30d=amount_ratio,
        )

    def _evict_old(self, state: _CardState, current_ts: datetime) -> None:
        threshold_5m = current_ts - timedelta(minutes=5)
        while state.recent_tx and state.recent_tx[0][0] < threshold_5m:
            state.recent_tx.popleft()

        threshold_30d = current_ts - timedelta(days=30)
        while state.amount_30d and state.amount_30d[0][0] < threshold_30d:
            state.amount_30d.popleft()

    def _compute_travel_anomaly(
        self,
        last_location: Tuple[float, float, datetime] | None,
        tx: Transaction,
    ) -> tuple[int, float]:
        if last_location is None:
            return 0, 0.0

        last_lat, last_lon, last_ts = last_location
        elapsed_hours = max((tx.timestamp - last_ts).total_seconds() / 3600.0, _EPSILON)
        distance_km = self._haversine_km(last_lat, last_lon, tx.latitude, tx.longitude)
        speed_kmh = distance_km / elapsed_hours

        impossible = int(speed_kmh > _IMPOSSIBLE_TRAVEL_THRESHOLD_KMH)
        return impossible, speed_kmh

    @staticmethod
    def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        lat1_r, lon1_r, lat2_r, lon2_r = map(radians, [lat1, lon1, lat2, lon2])
        dlat = lat2_r - lat1_r
        dlon = lon2_r - lon1_r

        a = sin(dlat / 2) ** 2 + cos(lat1_r) * cos(lat2_r) * sin(dlon / 2) ** 2
        c = 2 * asin(sqrt(a))
        return _EARTH_RADIUS_KM * c
