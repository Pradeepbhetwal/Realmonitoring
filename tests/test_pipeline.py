from __future__ import annotations

from datetime import datetime, timedelta

from realmonitoring.pipeline import FraudMonitoringPipeline
from realmonitoring.simulator import generate_sample_stream
from realmonitoring.types import Transaction


def test_pipeline_stream_outputs_decisions() -> None:
    pipeline = FraudMonitoringPipeline()
    decisions = [pipeline.process_transaction(tx) for tx in generate_sample_stream(seed=7)]

    assert len(decisions) == 12
    assert any(d.action in {"STEP_UP", "BLOCK"} for d in decisions)
    assert all(0.0 <= d.risk_score <= 1.0 for d in decisions)


def test_impossible_travel_reason_is_generated() -> None:
    pipeline = FraudMonitoringPipeline()

    tx1 = Transaction(
        transaction_id="tx1",
        card_id="card-x",
        user_id="user-x",
        amount=60.0,
        merchant_id="m1",
        merchant_category="grocery",
        latitude=39.9612,
        longitude=-82.9988,
        timestamp=datetime(2026, 7, 8, 10, 0, 0),
    )
    tx2 = Transaction(
        transaction_id="tx2",
        card_id="card-x",
        user_id="user-x",
        amount=1800.0,
        merchant_id="m2",
        merchant_category="luxury",
        latitude=51.5074,
        longitude=-0.1278,
        timestamp=datetime(2026, 7, 8, 10, 10, 0),
    )

    _ = pipeline.process_transaction(tx1)
    decision2 = pipeline.process_transaction(tx2)

    assert "IMPOSSIBLE_TRAVEL" in decision2.reason_codes
    assert decision2.action in {"STEP_UP", "BLOCK"}


def test_first_low_risk_transaction_is_approved() -> None:
    pipeline = FraudMonitoringPipeline()

    tx = Transaction(
        transaction_id="tx-low",
        card_id="card-low",
        user_id="user-low",
        amount=24.5,
        merchant_id="m-low",
        merchant_category="grocery",
        latitude=40.0,
        longitude=-83.0,
        timestamp=datetime.now() - timedelta(minutes=1),
    )

    decision = pipeline.process_transaction(tx)
    assert decision.action == "APPROVE"
