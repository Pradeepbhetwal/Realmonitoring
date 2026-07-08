from __future__ import annotations

from datetime import datetime

from realmonitoring.kafka_adapter import KafkaFraudAdapter


def test_kafka_adapter_process_message() -> None:
    adapter = KafkaFraudAdapter()

    payload = {
        "transaction_id": "k_tx_1",
        "card_id": "k_card",
        "user_id": "k_user",
        "amount": 220.0,
        "merchant_id": "k_m1",
        "merchant_category": "electronics",
        "latitude": 40.0,
        "longitude": -83.0,
        "timestamp": datetime(2026, 7, 8, 14, 0, 0).isoformat(),
    }

    decision = adapter.process_message(payload)
    assert decision["transaction_id"] == "k_tx_1"
    assert decision["action"] in {"APPROVE", "STEP_UP", "BLOCK"}
    assert 0.0 <= decision["risk_score"] <= 1.0


def test_kafka_adapter_rejects_bad_timestamp() -> None:
    adapter = KafkaFraudAdapter()
    bad_payload = {
        "transaction_id": "k_tx_bad",
        "card_id": "k_card",
        "user_id": "k_user",
        "amount": 220.0,
        "merchant_id": "k_m1",
        "merchant_category": "electronics",
        "latitude": 40.0,
        "longitude": -83.0,
        "timestamp": 1720435200,
    }

    try:
        adapter.process_message(bad_payload)
        assert False, "Expected ValueError for non-ISO timestamp"
    except ValueError as exc:
        assert "timestamp" in str(exc)
