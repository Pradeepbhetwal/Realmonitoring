from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter

from .features import FeatureEngineer
from .models import ModelEnsemble
from .types import Decision, Transaction


@dataclass(slots=True)
class Thresholds:
    approve_below: float = 0.35
    block_at_or_above: float = 0.70


class FraudMonitoringPipeline:
    """End-to-end online pipeline for real-time fraud decisions."""

    def __init__(self, thresholds: Thresholds | None = None) -> None:
        self.feature_engineer = FeatureEngineer()
        self.model_ensemble = ModelEnsemble()
        self.thresholds = thresholds or Thresholds()

    def process_transaction(self, tx: Transaction) -> Decision:
        start = perf_counter()
        fallback_used = False

        try:
            features = self.feature_engineer.compute(tx)
            model_scores = self.model_ensemble.score(features)
            risk_score = self.model_ensemble.aggregate_risk(model_scores)
            action, reasons = self._decide(risk_score, features.impossible_travel)
        except Exception:
            fallback_used = True
            risk_score = 0.5
            model_scores = self.model_ensemble.score(
                self.feature_engineer.compute(tx)
            )
            action = "STEP_UP"
            reasons = ["FALLBACK_PATH"]

        latency_ms = (perf_counter() - start) * 1000.0

        return Decision(
            transaction_id=tx.transaction_id,
            risk_score=risk_score,
            action=action,
            reason_codes=reasons,
            model_scores=model_scores,
            latency_ms=latency_ms,
            model_version=self.model_ensemble.model_version,
            fallback_used=fallback_used,
            metadata={"currency": tx.currency, "channel": tx.channel},
        )

    def _decide(self, risk_score: float, impossible_travel: int) -> tuple[str, list[str]]:
        reasons: list[str] = []

        if impossible_travel:
            reasons.append("IMPOSSIBLE_TRAVEL")
        if risk_score >= self.thresholds.block_at_or_above:
            reasons.append("HIGH_COMPOSITE_RISK")
            return "BLOCK", reasons
        if risk_score >= self.thresholds.approve_below:
            reasons.append("MEDIUM_RISK_REQUIRES_CHALLENGE")
            return "STEP_UP", reasons

        reasons.append("LOW_RISK")
        return "APPROVE", reasons
