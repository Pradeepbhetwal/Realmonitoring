from __future__ import annotations

from collections import Counter

from .pipeline import FraudMonitoringPipeline
from .simulator import generate_sample_stream


def run_demo() -> None:
    """Runs an in-memory transaction stream through the fraud pipeline."""
    pipeline = FraudMonitoringPipeline()

    decisions = []
    for tx in generate_sample_stream():
        decision = pipeline.process_transaction(tx)
        decisions.append(decision)
        print(
            f"{tx.transaction_id:>12} | amount=${tx.amount:>7.2f} | "
            f"risk={decision.risk_score:0.3f} | action={decision.action:<7} | "
            f"reasons={','.join(decision.reason_codes)}"
        )

    counts = Counter(d.action for d in decisions)
    avg_latency = sum(d.latency_ms for d in decisions) / len(decisions)

    print("\n--- Summary ---")
    print(f"Total transactions: {len(decisions)}")
    print(f"APPROVE: {counts.get('APPROVE', 0)}")
    print(f"STEP_UP: {counts.get('STEP_UP', 0)}")
    print(f"BLOCK:   {counts.get('BLOCK', 0)}")
    print(f"Average latency: {avg_latency:.2f} ms")


if __name__ == "__main__":
    run_demo()
