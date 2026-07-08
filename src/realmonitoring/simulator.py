from __future__ import annotations

import random
from datetime import datetime, timedelta
from typing import Iterable

from .types import Transaction


def generate_sample_stream(seed: int = 42) -> Iterable[Transaction]:
    """Creates a deterministic stream with both normal and suspicious behavior."""
    random.seed(seed)
    base = datetime(2026, 7, 8, 10, 0, 0)

    card_id = "card_001"
    user_id = "user_abc"

    # Mostly normal activity around Ohio.
    lat_ohio, lon_ohio = 39.9612, -82.9988
    for i in range(8):
        yield Transaction(
            transaction_id=f"tx_normal_{i}",
            card_id=card_id,
            user_id=user_id,
            amount=round(random.uniform(20, 120), 2),
            merchant_id=f"m_{i % 3}",
            merchant_category="grocery",
            latitude=lat_ohio + random.uniform(-0.03, 0.03),
            longitude=lon_ohio + random.uniform(-0.03, 0.03),
            timestamp=base + timedelta(minutes=i * 3),
        )

    # Suspicious burst + impossible travel to London.
    lat_london, lon_london = 51.5074, -0.1278
    burst_time = base + timedelta(minutes=25)
    for j in range(4):
        yield Transaction(
            transaction_id=f"tx_burst_{j}",
            card_id=card_id,
            user_id=user_id,
            amount=round(random.uniform(500, 2500), 2),
            merchant_id=f"lux_{j}",
            merchant_category="luxury",
            latitude=lat_london,
            longitude=lon_london,
            timestamp=burst_time + timedelta(minutes=j),
        )
