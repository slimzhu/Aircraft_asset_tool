"""Market and assumption loaders for V2 features."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.utils import identify_aircraft_family, load_csv, normalize_text


def load_engine_adjustments(csv_path: str | Path) -> pd.DataFrame:
    """Load engine adjustment assumptions."""
    return load_csv(csv_path)


def load_market_trends(csv_path: str | Path) -> pd.DataFrame:
    """Load market trend assumptions."""
    return load_csv(csv_path)


def get_engine_adjustment(
    aircraft_type: str,
    engine_type: str,
    engine_df: pd.DataFrame,
) -> dict:
    """Return matched engine adjustment assumptions for the aircraft family."""
    family = identify_aircraft_family(aircraft_type)
    normalized_engine = normalize_text(engine_type)

    family_rows = engine_df[engine_df["aircraft_family"] == family]
    for _, row in family_rows.iterrows():
        pattern = normalize_text(row["engine_pattern"])
        if pattern and pattern in normalized_engine:
            return {
                "aircraft_family": family,
                "engine_pattern": row["engine_pattern"],
                "value_adj_pct": float(row["value_adj_pct"]),
                "risk_adj_score": int(row["risk_adj_score"]),
                "maintenance_reserve_multiplier": float(
                    row["maintenance_reserve_multiplier"]
                ),
                "notes": row["notes"],
                "matched": True,
            }

    return {
        "aircraft_family": family,
        "engine_pattern": "Unmapped",
        "value_adj_pct": 0.0,
        "risk_adj_score": 0,
        "maintenance_reserve_multiplier": 1.0,
        "notes": "No engine-specific assumption matched; neutral fallback used.",
        "matched": False,
    }


def get_market_trend(aircraft_type: str, trend_df: pd.DataFrame) -> dict:
    """Return market trend assumptions for the aircraft family."""
    family = identify_aircraft_family(aircraft_type)
    matches = trend_df[trend_df["aircraft_family"] == family]
    if matches.empty:
        matches = trend_df[trend_df["aircraft_family"] == "other"]

    row = matches.iloc[0]
    return {
        "aircraft_family": row["aircraft_family"],
        "market_segment": row["market_segment"],
        "demand_outlook": row["demand_outlook"],
        "lease_rate_trend_pct": float(row["lease_rate_trend_pct"]),
        "value_trend_pct": float(row["value_trend_pct"]),
        "commentary": row["commentary"],
    }
