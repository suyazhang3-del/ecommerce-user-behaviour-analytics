"""Generate synthetic e-commerce behaviour data for a public portfolio demo.

The generated file contains no company or customer data. Its only purpose is to
exercise the analysis pipeline end to end.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


SEED = 42
N_USERS = 600
N_CATEGORIES = 30
PRODUCTS_PER_CATEGORY = 60
ANALYSIS_END = pd.Timestamp("2026-01-31", tz="UTC")


def make_timestamp(rng: np.random.Generator, days_low: int, days_high: int) -> int:
    days_ago = int(rng.integers(days_low, days_high + 1))
    seconds = int(rng.integers(0, 86_400))
    return int((ANALYSIS_END - pd.Timedelta(days=days_ago, seconds=seconds)).timestamp())


def add_event(
    records: list[dict[str, int | str]],
    rng: np.random.Generator,
    user_id: int,
    behaviour: str,
    category: int,
    days_low: int,
    days_high: int,
) -> None:
    product_id = category * 1_000 + int(rng.integers(1, PRODUCTS_PER_CATEGORY + 1))
    records.append(
        {
            "user_id": user_id,
            "product_id": product_id,
            "category": category,
            "be_type": behaviour,
            "create_time": make_timestamp(rng, days_low, days_high),
        }
    )


def main() -> None:
    rng = np.random.default_rng(SEED)
    records: list[dict[str, int | str]] = []
    segment_choices = np.array(["core", "consider", "developing", "lapsed"])
    segment_probabilities = np.array([0.16, 0.28, 0.36, 0.20])

    category_weights = np.linspace(1.8, 0.6, N_CATEGORIES)
    category_weights /= category_weights.sum()

    for user_id in range(1, N_USERS + 1):
        segment = str(rng.choice(segment_choices, p=segment_probabilities))
        if segment == "core":
            counts = {"pv": rng.integers(30, 70), "fav": rng.integers(5, 14), "cart": rng.integers(6, 16), "buy": rng.integers(10, 23)}
            buy_days = (0, 7)
        elif segment == "consider":
            counts = {"pv": rng.integers(65, 145), "fav": rng.integers(10, 25), "cart": rng.integers(8, 22), "buy": rng.integers(0, 2)}
            buy_days = (5, 20)
        elif segment == "developing":
            counts = {"pv": rng.integers(20, 60), "fav": rng.integers(2, 10), "cart": rng.integers(2, 9), "buy": rng.integers(2, 7)}
            buy_days = (0, 15)
        else:
            counts = {"pv": rng.integers(5, 25), "fav": rng.integers(0, 4), "cart": rng.integers(0, 4), "buy": rng.integers(1, 5)}
            buy_days = (18, 28)

        for behaviour in ("pv", "fav", "cart"):
            for _ in range(int(counts[behaviour])):
                category = int(rng.choice(np.arange(1, N_CATEGORIES + 1), p=category_weights))
                add_event(records, rng, user_id, behaviour, category, 0, 28)

        buy_count = int(counts["buy"])
        buy_categories: list[int] = []
        if segment == "core" and buy_count >= 4:
            if rng.random() < 0.72:
                buy_categories.extend([1, 2])
            if rng.random() < 0.48:
                buy_categories.extend([5, 7])
        while len(buy_categories) < buy_count:
            buy_categories.append(int(rng.choice(np.arange(1, N_CATEGORIES + 1), p=category_weights)))
        rng.shuffle(buy_categories)
        for category in buy_categories[:buy_count]:
            add_event(records, rng, user_id, "buy", category, *buy_days)

    frame = pd.DataFrame.from_records(records).sort_values("create_time")
    destination = Path(__file__).resolve().parents[1] / "data" / "demo_user_behavior.csv"
    destination.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(destination, index=False)
    print(f"Generated {len(frame):,} synthetic events at {destination}")


if __name__ == "__main__":
    main()

