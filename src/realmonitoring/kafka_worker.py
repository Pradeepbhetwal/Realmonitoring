from __future__ import annotations

from .kafka_adapter import KafkaFraudAdapter


def main() -> None:
    adapter = KafkaFraudAdapter()
    adapter.run_forever()


if __name__ == "__main__":
    main()
