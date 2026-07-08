from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Optional


@dataclass(slots=True)
class Transaction:
    """Single card transaction event consumed from a stream."""

    transaction_id: str
    card_id: str
    user_id: str
    amount: float
    merchant_id: str
    merchant_category: str
    latitude: float
    longitude: float
    timestamp: datetime
    channel: str = "card_present"
    currency: str = "USD"
    metadata: Dict[str, str] = field(default_factory=dict)


@dataclass(slots=True)
class FeatureVector:
    """Computed online features for one transaction."""

    tx_count_5m: int
    amount_sum_5m: float
    impossible_travel: int
    travel_speed_kmh: float
    amount_zscore_30d: float
    amount_ratio_to_avg_30d: float


@dataclass(slots=True)
class ModelScores:
    """Normalized model outputs used for final risk aggregation."""

    xgb_like_score: float
    isolation_score: float
    autoencoder_score: float
    graph_score: float


@dataclass(slots=True)
class Decision:
    """Final fraud decision returned to the payment system."""

    transaction_id: str
    risk_score: float
    action: str
    reason_codes: list[str]
    model_scores: ModelScores
    latency_ms: float
    model_version: str
    fallback_used: bool = False
    metadata: Optional[Dict[str, str]] = None
