from __future__ import annotations

from typing import Any

from fastapi import FastAPI

from .contracts import ScoreResponse, TransactionRequest
from .pipeline import FraudMonitoringPipeline
from .transforms import decision_to_payload, transaction_from_mapping


def create_app() -> FastAPI:
    app = FastAPI(title="Realmonitoring Fraud Scoring API", version="0.1.0")
    pipeline = FraudMonitoringPipeline()

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/score", response_model=ScoreResponse)
    def score(transaction: TransactionRequest) -> dict[str, Any]:
        tx = transaction_from_mapping(transaction.model_dump())
        decision = pipeline.process_transaction(tx)
        return decision_to_payload(decision)

    return app


app = create_app()
