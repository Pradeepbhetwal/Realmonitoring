# Architecture Overview

This project implements a modular, real-time fraud monitoring reference system.

## High-Level Flow

`[Transaction Event] -> [Feature Engineering] -> [Model Ensemble] -> [Decision] -> [Action]`

For production-style streaming:

`[Kafka topic: transactions.raw] -> [KafkaFraudAdapter] -> [FraudMonitoringPipeline] -> [Kafka topic: transactions.decision]`

For online API scoring:

`[HTTP /score] -> [FastAPI app] -> [FraudMonitoringPipeline] -> [JSON decision]`

## Modules

- `src/realmonitoring/types.py`
  - Core dataclasses used across the system (`Transaction`, `FeatureVector`, `ModelScores`, `Decision`).

- `src/realmonitoring/features.py`
  - Stateful stream feature engineering:
    - 5-minute velocity (`tx_count_5m`, `amount_sum_5m`)
    - Impossible travel (Haversine + speed threshold)
    - 30-day amount baseline deviation

- `src/realmonitoring/models.py`
  - Lightweight ensemble approximating:
    - XGBoost-like supervised risk
    - Isolation-Forest-like anomaly score
    - Autoencoder-like reconstruction score
    - Graph-risk proxy score

- `src/realmonitoring/pipeline.py`
  - Orchestrates feature computation + model scoring + threshold policy to output `APPROVE`, `STEP_UP`, or `BLOCK`.

- `src/realmonitoring/contracts.py`
  - Shared API request/response contracts (Pydantic models).

- `src/realmonitoring/transforms.py`
  - Shared conversion/serialization helpers used by both API and Kafka:
    - request payload -> `Transaction`
    - `Decision` -> JSON-safe payload

- `src/realmonitoring/api.py`
  - FastAPI service for synchronous scoring.

- `src/realmonitoring/kafka_adapter.py`
  - Streaming adapter for Kafka consumer/producer loop.

- `src/realmonitoring/kafka_worker.py`
  - CLI entrypoint for running adapter loop.

## Modularity Principles Used

1. **Single Responsibility**
   - Feature engineering, model scoring, transport adapters, and serialization are isolated.

2. **Shared Domain Layer**
   - Domain dataclasses in `types.py` prevent transport-specific coupling.

3. **Shared Transform Layer**
   - `transforms.py` removes duplicate mapping logic between HTTP and Kafka surfaces.

4. **Pluggable Interfaces**
   - `KafkaFraudAdapter` accepts an injected `FraudMonitoringPipeline` for testability and extension.

## Extension Points

- Replace synthetic model logic in `models.py` with real trained models.
- Swap in online feature store lookups in `features.py`.
- Add drift metrics and model registry hooks in `pipeline.py`.
- Add async queue/outbox support for resilient decision publication.
