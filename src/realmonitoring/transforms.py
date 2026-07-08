from __future__ import annotations

from dataclasses import asdict
from datetime import datetime
from typing import Any, Mapping

from .types import Decision, Transaction


def parse_timestamp(value: Any) -> datetime:
    if isinstance(value, datetime):
        return value
    if isinstance(value, str):
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    raise ValueError("payload.timestamp must be an ISO-8601 string or datetime")


def transaction_from_mapping(payload: Mapping[str, Any]) -> Transaction:
    metadata = payload.get("metadata") or {}
    if not isinstance(metadata, Mapping):
        raise ValueError("payload.metadata must be an object")

    return Transaction(
        transaction_id=str(payload["transaction_id"]),
        card_id=str(payload["card_id"]),
        user_id=str(payload["user_id"]),
        amount=float(payload["amount"]),
        merchant_id=str(payload["merchant_id"]),
        merchant_category=str(payload["merchant_category"]),
        latitude=float(payload["latitude"]),
        longitude=float(payload["longitude"]),
        timestamp=parse_timestamp(payload.get("timestamp")),
        channel=str(payload.get("channel", "card_present")),
        currency=str(payload.get("currency", "USD")),
        metadata={str(k): str(v) for k, v in metadata.items()},
    )


def decision_to_payload(decision: Decision) -> dict[str, Any]:
    payload = asdict(decision)
    payload["model_scores"] = asdict(decision.model_scores)
    return payload
