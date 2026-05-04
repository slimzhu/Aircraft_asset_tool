"""Batch analysis helpers for CSV-driven screening."""

from __future__ import annotations

import pandas as pd

from src.analysis import build_analysis_payload


REQUIRED_BATCH_COLUMNS = {
    "aircraft_type",
    "age_years",
    "flight_hours",
    "flight_cycles",
    "status",
    "engine_type",
    "llp_remaining_pct",
    "next_shop_visit_years",
    "market_demand_score",
    "monthly_lease_rate_usd",
    "lrf_pct",
    "current_lease_status",
    "operator_credit_score",
    "remaining_lease_years",
    "discount_rate_pct",
    "residual_value_pct_of_reference",
}


def validate_batch_columns(df: pd.DataFrame) -> list[str]:
    """Return any required columns that are missing from the batch input."""
    return sorted(REQUIRED_BATCH_COLUMNS - set(df.columns))


def run_batch_analysis(
    batch_df: pd.DataFrame,
    base_values_df: pd.DataFrame,
    engine_adjustments_df: pd.DataFrame,
    market_trends_df: pd.DataFrame,
) -> pd.DataFrame:
    """Run the screening pipeline across every input row."""
    rows: list[dict] = []

    for index, row in batch_df.iterrows():
        try:
            payload = build_analysis_payload(
                aircraft_type=str(row["aircraft_type"]),
                age_years=float(row["age_years"]),
                flight_hours=int(row["flight_hours"]),
                flight_cycles=int(row["flight_cycles"]),
                status=str(row["status"]),
                engine_type=str(row["engine_type"]),
                llp_remaining_pct=float(row["llp_remaining_pct"]),
                next_shop_visit_years=float(row["next_shop_visit_years"]),
                market_demand_score=int(row["market_demand_score"]),
                monthly_lease_rate_usd=float(row["monthly_lease_rate_usd"]),
                lrf_pct=float(row["lrf_pct"]),
                current_lease_status=str(row["current_lease_status"]),
                operator_credit_score=int(row["operator_credit_score"]),
                remaining_lease_years=float(row["remaining_lease_years"]),
                discount_rate_pct=float(row["discount_rate_pct"]),
                residual_value_pct_of_reference=float(row["residual_value_pct_of_reference"]),
                base_values_df=base_values_df,
                engine_adjustments_df=engine_adjustments_df,
                market_trends_df=market_trends_df,
            )
            rows.append(
                {
                    "row_number": index + 1,
                    "aircraft_type": row["aircraft_type"],
                    "engine_type": row["engine_type"],
                    "status": row["status"],
                    "depreciation_value_m": payload["depreciation_result"]["final_value"],
                    "lrf_value_m": (
                        payload["lrf_result"]["final_value_m"]
                        if payload["lrf_result"] is not None
                        else None
                    ),
                    "reference_value_m": payload["reference_value_m"],
                    "lease_npv_m": payload["lease_npv_result"]["total_npv_m"],
                    "monthly_reserve_usd": payload["reserve_result"]["monthly_reserve_usd"],
                    "technical_risk": payload["risk_result"]["risk_label"],
                    "technical_risk_score": payload["risk_result"]["total_score"],
                    "recommendation": payload["recommendation_result"]["recommendation"],
                    "market_outlook": payload["market_trend"]["demand_outlook"],
                    "engine_assumption": payload["engine_adjustment"]["engine_pattern"],
                    "notes": payload["recommendation_result"]["summary_reason"],
                }
            )
        except Exception as exc:
            rows.append(
                {
                    "row_number": index + 1,
                    "aircraft_type": row.get("aircraft_type", "Unknown"),
                    "recommendation": "ERROR",
                    "notes": str(exc),
                }
            )

    return pd.DataFrame(rows)
