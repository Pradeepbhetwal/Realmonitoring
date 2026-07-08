from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class TransactionRequest(BaseModel):
    transaction_id: str = Field(..., examples=["tx_123"])
    card_id: str
    user_id: str
    amount: float = Field(..., ge=0)
    merchant_id: str
    merchant_category: str
    latitude: float
    longitude: float
    timestamp: datetime
    channel: str = "card_present"
    currency: str = "USD"
    metadata: dict[str, str] = Field(default_factory=dict)


class ScoreResponse(BaseModel):
    transaction_id: str
    risk_score: float
    action: str
    reason_codes: list[str]
    model_scores: dict[str, float]
    latency_ms: float
    model_version: str
    fallback_used: bool
    metadata: dict[str, str] | None
