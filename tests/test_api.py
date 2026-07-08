from __future__ import annotations

from datetime import datetime

from fastapi.testclient import TestClient

from realmonitoring.api import create_app


def test_health_endpoint() -> None:
    client = TestClient(create_app())
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_score_endpoint_returns_decision() -> None:
    client = TestClient(create_app())

    payload = {
        "transaction_id": "api_tx_1",
        "card_id": "card_api",
        "user_id": "user_api",
        "amount": 120.5,
        "merchant_id": "m_api",
        "merchant_category": "grocery",
        "latitude": 39.9612,
        "longitude": -82.9988,
        "timestamp": datetime(2026, 7, 8, 12, 0, 0).isoformat(),
    }

    response = client.post("/score", json=payload)
    body = response.json()

    assert response.status_code == 200
    assert body["transaction_id"] == "api_tx_1"
    assert body["action"] in {"APPROVE", "STEP_UP", "BLOCK"}
    assert 0.0 <= body["risk_score"] <= 1.0
    assert "model_scores" in body
