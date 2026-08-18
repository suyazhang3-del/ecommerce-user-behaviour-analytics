"""Reproducible business-analytics pipeline for user-behaviour events.

The public demo intentionally uses a small dependency set. K-Means and
pairwise association-rule calculations are implemented transparently here so
reviewers can inspect the analytical logic without a notebook or database.
"""

from __future__ import annotations

import argparse
import json
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageColor, ImageDraw, ImageFont


REQUIRED_COLUMNS = {"user_id", "product_id", "category", "be_type", "create_time"}
BEHAVIOURS = ("pv", "fav", "cart", "buy")
PALETTE = {
    "navy": "#173B57",
    "blue": "#2C7FB8",
    "teal": "#2A9D8F",
    "gold": "#E9C46A",
    "coral": "#E76F51",
}


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    filename = "arialbd.ttf" if bold else "arial.ttf"
    try:
        return ImageFont.truetype(str(Path("C:/Windows/Fonts") / filename), size=size)
    except OSError:
        return ImageFont.load_default()


def save_horizontal_bars(
    labels: list[str],
    values: list[float],
    destination: Path,
    title: str,
    value_format: str = ",.0f",
) -> None:
    """Save a dependency-light horizontal bar chart with Pillow."""
    width, height = 1200, max(500, 170 + len(labels) * 86)
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    draw.text((60, 42), title, fill=PALETTE["navy"], font=_font(34, bold=True))
    left, right, top = 310, 1100, 125
    maximum = max(values) if values else 1
    colors = [PALETTE["blue"], PALETTE["teal"], PALETTE["gold"], PALETTE["coral"]]
    for index, (label, value) in enumerate(zip(labels, values)):
        y = top + index * 86
        draw.text((60, y + 12), label, fill=PALETTE["navy"], font=_font(23))
        draw.rounded_rectangle((left, y, right, y + 52), radius=12, fill="#EDF3F6")
        bar_right = left + max(4, int((right - left) * value / maximum))
        draw.rounded_rectangle((left, y, bar_right, y + 52), radius=12, fill=colors[index % len(colors)])
        draw.text((min(bar_right + 14, right - 120), y + 12), format(value, value_format), fill=PALETTE["navy"], font=_font(22, bold=True))
    destination.parent.mkdir(parents=True, exist_ok=True)
    image.save(destination, quality=95)


def load_events(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    missing = REQUIRED_COLUMNS - set(frame.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    frame = frame[list(REQUIRED_COLUMNS)].copy()
    frame = frame.dropna(subset=["user_id", "product_id", "category", "be_type", "create_time"])
    frame = frame[frame["be_type"].isin(BEHAVIOURS)].copy()
    frame["event_time"] = pd.to_datetime(frame["create_time"], unit="s", utc=True, errors="coerce")
    frame = frame.dropna(subset=["event_time"])
    for column in ("user_id", "product_id", "category"):
        frame[column] = frame[column].astype(int)
    return frame


def ensure_behaviour_columns(pivot: pd.DataFrame) -> pd.DataFrame:
    for behaviour in BEHAVIOURS:
        if behaviour not in pivot.columns:
            pivot[behaviour] = 0
    return pivot


def save_event_funnel(frame: pd.DataFrame, output: Path) -> dict[str, int | float]:
    counts = frame["be_type"].value_counts()
    pv = int(counts.get("pv", 0))
    consideration = int(counts.get("fav", 0) + counts.get("cart", 0))
    buy = int(counts.get("buy", 0))
    ratio = buy / pv if pv else float("nan")
    table = pd.DataFrame(
        {"stage": ["Browse (PV)", "Favourite + Cart", "Purchase"], "event_count": [pv, consideration, buy]}
    )
    table.to_csv(output / "event_funnel.csv", index=False)
    save_horizontal_bars(
        table["stage"].tolist(),
        table["event_count"].astype(float).tolist(),
        output / "event_funnel.png",
        "Event-Level Behaviour Funnel",
    )
    return {
        "pv_events": pv,
        "consideration_events": consideration,
        "buy_events": buy,
        "pv_to_buy_event_ratio": ratio,
    }


def build_user_features(frame: pd.DataFrame) -> pd.DataFrame:
    user_counts = frame.groupby(["user_id", "be_type"]).size().unstack(fill_value=0)
    user_counts = ensure_behaviour_columns(user_counts)
    user_counts["interest"] = user_counts["fav"] + user_counts["cart"]
    reference_time = frame["event_time"].max()
    last_purchase = frame.loc[frame["be_type"] == "buy"].groupby("user_id")["event_time"].max()
    recency = (reference_time - last_purchase).dt.days.rename("R")
    maximum_recency = max(30, int((reference_time - frame["event_time"].min()).days) + 1)
    features = user_counts[["buy", "pv", "interest"]].join(recency).fillna({"R": maximum_recency})
    return features.rename(columns={"buy": "F"})


def run_rf_segmentation(frame: pd.DataFrame, output: Path) -> pd.DataFrame:
    purchases = frame[frame["be_type"] == "buy"].copy()
    if purchases.empty:
        return pd.DataFrame()
    reference_time = purchases["event_time"].max()
    rf = purchases.groupby("user_id").agg(
        R=("event_time", lambda values: int((reference_time - values.max()).days)),
        F=("be_type", "size"),
    )
    rf["R_score"] = (rf["R"] < rf["R"].mean()).astype(int)
    rf["F_score"] = (rf["F"] > rf["F"].mean()).astype(int)
    labels = {
        (1, 1): "High-value",
        (1, 0): "Newly active",
        (0, 1): "Lapsed loyal",
        (0, 0): "Low-engagement",
    }
    rf["segment"] = [labels[(r, f)] for r, f in zip(rf["R_score"], rf["F_score"])]
    rf.reset_index().to_csv(output / "rf_segments.csv", index=False)
    rf["segment"].value_counts().rename_axis("segment").reset_index(name="users").to_csv(
        output / "rf_segment_counts.csv", index=False
    )
    return rf


def _standardise(values: np.ndarray) -> np.ndarray:
    deviations = values.std(axis=0)
    deviations[deviations == 0] = 1
    return (values - values.mean(axis=0)) / deviations


def _kmeans(values: np.ndarray, clusters: int = 4, seed: int = 42, iterations: int = 100) -> np.ndarray:
    """Small deterministic K-Means implementation for the public demo."""
    if len(values) < clusters:
        raise ValueError(f"K-Means requires at least {clusters} users")
    rng = np.random.default_rng(seed)
    centres = values[rng.choice(len(values), size=clusters, replace=False)].copy()
    labels = np.zeros(len(values), dtype=int)
    for _ in range(iterations):
        distances = ((values[:, None, :] - centres[None, :, :]) ** 2).sum(axis=2)
        new_labels = distances.argmin(axis=1)
        if np.array_equal(new_labels, labels):
            break
        labels = new_labels
        for cluster in range(clusters):
            members = values[labels == cluster]
            centres[cluster] = members.mean(axis=0) if len(members) else values[rng.integers(len(values))]
    return labels


def _save_cluster_scatter(clustered: pd.DataFrame, destination: Path) -> None:
    width, height = 1100, 700
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    draw.text((55, 35), "K-Means User Clusters", fill=PALETTE["navy"], font=_font(34, bold=True))
    left, top, right, bottom = 115, 115, 1040, 610
    draw.line((left, bottom, right, bottom), fill="#8AA0AE", width=3)
    draw.line((left, top, left, bottom), fill="#8AA0AE", width=3)
    max_r = max(float(clustered["R"].max()), 1)
    max_f = max(float(clustered["F"].max()), 1)
    colors = [PALETTE["blue"], PALETTE["teal"], PALETTE["gold"], PALETTE["coral"]]
    for row in clustered.itertuples():
        x = left + float(row.R) / max_r * (right - left)
        y = bottom - float(row.F) / max_f * (bottom - top)
        color = colors[int(row.cluster) % len(colors)]
        draw.ellipse((x - 4, y - 4, x + 4, y + 4), fill=color)
    draw.text((420, 640), "Recency: days since last purchase", fill=PALETTE["navy"], font=_font(22))
    draw.text((25, 290), "F", fill=PALETTE["navy"], font=_font(22, bold=True))
    for cluster, color in enumerate(colors):
        x = 690 + (cluster % 2) * 150
        y = 45 + (cluster // 2) * 30
        draw.ellipse((x, y, x + 14, y + 14), fill=color)
        draw.text((x + 22, y - 5), f"Cluster {cluster}", fill=PALETTE["navy"], font=_font(17))
    image.save(destination, quality=95)


def run_kmeans(features: pd.DataFrame, output: Path) -> pd.DataFrame:
    model_columns = ["R", "F", "pv", "interest"]
    values = features[model_columns].to_numpy(dtype=float)
    clustered = features.copy()
    clustered["cluster"] = _kmeans(_standardise(values), clusters=4)
    profile = clustered.groupby("cluster")[model_columns].mean().round(3)
    profile.to_csv(output / "cluster_profiles.csv")
    clustered.reset_index().to_csv(output / "user_clusters.csv", index=False)
    _save_cluster_scatter(clustered, output / "kmeans_clusters.png")
    return profile


def screen_outliers(features: pd.DataFrame, output: Path) -> dict[str, float | int]:
    purchase_threshold = float(features["F"].quantile(0.995))
    browsing_threshold = float(features["pv"].quantile(0.995))
    flags = features[(features["F"] > purchase_threshold) | (features["pv"] > browsing_threshold)].copy()
    flags["high_purchase_flag"] = flags["F"] > purchase_threshold
    flags["high_browsing_flag"] = flags["pv"] > browsing_threshold
    flags.reset_index().to_csv(output / "outlier_review_flags.csv", index=False)
    return {
        "purchase_threshold": purchase_threshold,
        "browsing_threshold": browsing_threshold,
        "high_purchase_users": int((features["F"] > purchase_threshold).sum()),
        "high_browsing_users": int((features["pv"] > browsing_threshold).sum()),
    }


def run_product_analysis(frame: pd.DataFrame, output: Path) -> dict[str, float | int]:
    product = frame.groupby(["product_id", "category", "be_type"]).size().unstack(fill_value=0)
    product = ensure_behaviour_columns(product).reset_index()
    product.to_csv(output / "product_metrics.csv", index=False)
    top_pv = set(product.nlargest(20, "pv")["product_id"])
    top_buy = set(product.nlargest(20, "buy")["product_id"])
    overlap = len(top_pv & top_buy)
    selling = product[product["buy"] > 0].sort_values("buy", ascending=False).copy()
    if selling.empty:
        pareto_share = float("nan")
    else:
        selling["cumulative_share"] = selling["buy"].cumsum() / selling["buy"].sum()
        products_to_80 = int(np.argmax(selling["cumulative_share"].to_numpy() >= 0.80) + 1)
        pareto_share = products_to_80 / len(selling)
    return {
        "unique_products": int(product["product_id"].nunique()),
        "top20_overlap": overlap,
        "selling_products_to_80pct": pareto_share,
    }


def run_apriori(frame: pd.DataFrame, output: Path) -> dict[str, int | float]:
    """Calculate pairwise association rules for VIP category baskets."""
    purchases = frame[frame["be_type"] == "buy"].copy()
    if purchases.empty:
        return {"vip_users": 0, "rule_count": 0, "maximum_lift": float("nan")}
    top_categories = purchases["category"].value_counts().head(50).index
    focused = purchases[purchases["category"].isin(top_categories)]
    purchase_frequency = focused.groupby("user_id").size()
    vip_threshold = purchase_frequency.quantile(0.75)
    vip_users = purchase_frequency[purchase_frequency > vip_threshold].index
    vip = focused[focused["user_id"].isin(vip_users)]
    basket = vip.groupby(["user_id", "category"]).size().unstack(fill_value=0).gt(0)
    if basket.empty:
        return {"vip_users": 0, "rule_count": 0, "maximum_lift": float("nan")}

    observations = len(basket)
    item_support = basket.sum(axis=0) / observations
    rows: list[dict[str, float | int]] = []
    for first, second in combinations(basket.columns, 2):
        pair_support = float((basket[first] & basket[second]).sum() / observations)
        if pair_support < 0.02:
            continue
        for antecedent, consequent in ((first, second), (second, first)):
            a_support = float(item_support[antecedent])
            c_support = float(item_support[consequent])
            confidence = pair_support / a_support if a_support else 0.0
            lift = confidence / c_support if c_support else 0.0
            if lift <= 1.1:
                continue
            conviction = (1 - c_support) / (1 - confidence) if confidence < 1 else float("inf")
            rows.append(
                {
                    "antecedents": int(antecedent),
                    "consequents": int(consequent),
                    "antecedent_support": a_support,
                    "consequent_support": c_support,
                    "support": pair_support,
                    "confidence": confidence,
                    "lift": lift,
                    "leverage": pair_support - a_support * c_support,
                    "conviction": conviction,
                }
            )
    rules = pd.DataFrame(rows)
    if rules.empty:
        rules = pd.DataFrame(
            columns=[
                "antecedents",
                "consequents",
                "antecedent_support",
                "consequent_support",
                "support",
                "confidence",
                "lift",
                "leverage",
                "conviction",
            ]
        )
    else:
        rules = rules.sort_values("lift", ascending=False)
    rules.to_csv(output / "association_rules.csv", index=False)
    top_rules = rules.head(10)
    if not top_rules.empty:
        save_horizontal_bars(
            [f"{int(row.antecedents)} -> {int(row.consequents)}" for row in top_rules.itertuples()],
            top_rules["lift"].astype(float).tolist(),
            output / "association_rules.png",
            "Top VIP Association Rules by Lift",
            value_format=".2f",
        )
    maximum_lift = float(rules["lift"].max()) if not rules.empty else float("nan")
    return {
        "vip_users": int(len(vip_users)),
        "rule_count": int(len(rules)),
        "maximum_lift": maximum_lift,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="CSV file containing behaviour events")
    parser.add_argument("--output", type=Path, required=True, help="Directory for analytical outputs")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)

    frame = load_events(args.input)
    funnel = save_event_funnel(frame, args.output)
    features = build_user_features(frame)
    rf = run_rf_segmentation(frame, args.output)
    clusters = run_kmeans(features, args.output)
    outliers = screen_outliers(features, args.output)
    product = run_product_analysis(frame, args.output)
    apriori_summary = run_apriori(frame, args.output)

    summary = {
        "events": int(len(frame)),
        "users": int(frame["user_id"].nunique()),
        "buyers": int(len(rf)),
        "funnel": funnel,
        "outliers": outliers,
        "product_analysis": product,
        "apriori": apriori_summary,
        "cluster_profiles": clusters.reset_index().to_dict(orient="records"),
        "note": "Demo outputs are synthetic and differ from verified portfolio results.",
    }
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
