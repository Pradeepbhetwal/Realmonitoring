from __future__ import annotations

from dataclasses import dataclass

from .types import FeatureVector, ModelScores


def _clamp01(value: float) -> float:
    return max(0.0, min(1.0, value))


@dataclass(slots=True)
class ModelEnsemble:
    """Lightweight approximation of a production fraud model stack."""

    model_version: str = "v0.1-reference"

    def score(self, features: FeatureVector) -> ModelScores:
        xgb_like = self._xgb_like(features)
        isolation = self._isolation_forest_like(features)
        autoencoder = self._autoencoder_like(features)
        graph = self._graph_risk_like(features)

        return ModelScores(
            xgb_like_score=xgb_like,
            isolation_score=isolation,
            autoencoder_score=autoencoder,
            graph_score=graph,
        )

    def aggregate_risk(self, model_scores: ModelScores) -> float:
        weights = {
            "xgb": 0.45,
            "iso": 0.2,
            "ae": 0.2,
            "graph": 0.15,
        }
        risk = (
            model_scores.xgb_like_score * weights["xgb"]
            + model_scores.isolation_score * weights["iso"]
            + model_scores.autoencoder_score * weights["ae"]
            + model_scores.graph_score * weights["graph"]
        )
        return _clamp01(risk)

    def _xgb_like(self, f: FeatureVector) -> float:
        score = (
            0.08 * min(f.tx_count_5m, 10)
            + 0.35 * f.impossible_travel
            + 0.04 * max(f.amount_zscore_30d, 0.0)
            + 0.06 * max(f.amount_ratio_to_avg_30d - 1.0, 0.0)
        )
        return _clamp01(score)

    def _isolation_forest_like(self, f: FeatureVector) -> float:
        rarity = (
            0.2 * min(f.tx_count_5m / 5.0, 1.0)
            + 0.25 * min(abs(f.amount_zscore_30d) / 8.0, 1.0)
            + 0.4 * f.impossible_travel
        )
        return _clamp01(rarity)

    def _autoencoder_like(self, f: FeatureVector) -> float:
        reconstruction_error = (
            0.18 * min(abs(f.amount_ratio_to_avg_30d - 1.0), 3.0)
            + 0.2 * min(abs(f.amount_zscore_30d) / 6.0, 1.0)
            + 0.2 * f.impossible_travel
        )
        return _clamp01(reconstruction_error)

    def _graph_risk_like(self, f: FeatureVector) -> float:
        graph_proxy = (
            0.1 * min(f.tx_count_5m / 4.0, 1.0)
            + 0.25 * min(f.amount_sum_5m / 10000.0, 1.0)
            + 0.2 * f.impossible_travel
        )
        return _clamp01(graph_proxy)
