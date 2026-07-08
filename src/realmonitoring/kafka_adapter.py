from __future__ import annotations

import json
from typing import Any, Dict, Iterable

from .pipeline import FraudMonitoringPipeline
from .transforms import decision_to_payload, transaction_from_mapping


class KafkaFraudAdapter:
    """Kafka consumer/producer adapter for online fraud decisioning."""

    def __init__(
        self,
        pipeline: FraudMonitoringPipeline | None = None,
        input_topic: str = "transactions.raw",
        output_topic: str = "transactions.decision",
        bootstrap_servers: str = "localhost:9092",
        group_id: str = "realmonitoring",
    ) -> None:
        self.pipeline = pipeline or FraudMonitoringPipeline()
        self.input_topic = input_topic
        self.output_topic = output_topic
        self.bootstrap_servers = bootstrap_servers
        self.group_id = group_id

    def process_message(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        tx = transaction_from_mapping(payload)
        decision = self.pipeline.process_transaction(tx)
        return decision_to_payload(decision)

    def process_batch(self, payloads: Iterable[Dict[str, Any]]) -> list[Dict[str, Any]]:
        return [self.process_message(payload) for payload in payloads]

    def run_forever(self) -> None:
        try:
            from kafka import KafkaConsumer, KafkaProducer
        except ImportError as exc:  # pragma: no cover
            raise RuntimeError(
                "kafka-python is required to run the Kafka adapter. "
                "Install dependencies from requirements.txt first."
            ) from exc

        consumer = KafkaConsumer(
            self.input_topic,
            bootstrap_servers=self.bootstrap_servers,
            group_id=self.group_id,
            value_deserializer=lambda value: json.loads(value.decode("utf-8")),
            auto_offset_reset="latest",
            enable_auto_commit=True,
        )

        producer = KafkaProducer(
            bootstrap_servers=self.bootstrap_servers,
            value_serializer=lambda value: json.dumps(value).encode("utf-8"),
        )

        for record in consumer:  # pragma: no cover
            decision_payload = self.process_message(record.value)
            producer.send(self.output_topic, value=decision_payload)
