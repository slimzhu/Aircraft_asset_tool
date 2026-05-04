"""Valuation logic for the aircraft asset screening tool."""

from __future__ import annotations

import pandas as pd

from src.utils import get_age_band as shared_get_age_band
from src.utils import identify_aircraft_family as shared_identify_aircraft_family
from src.utils import is_narrowbody
from src.utils import load_csv


def get_age_band(age_years: float) -> str:
    """Return the configured age band string."""
    return shared_get_age_band(age_years)


def load_base_values(csv_path: str) -> pd.DataFrame:
    """Load base aircraft values from CSV."""
    return load_csv(csv_path)


def lookup_base_value(aircraft_type: str, age_band: str, df: pd.DataFrame) -> float:
    """Return the base value in USD millions for the aircraft and age band."""
    matches = df[
        (df["aircraft_type"].str.upper() == aircraft_type.upper())
        & (df["age_band"] == age_band)
    ]
    if matches.empty:
        raise ValueError(
            f"No base value found for aircraft_type={aircraft_type} and age_band={age_band}."
        )
    return float(matches.iloc[0]["base_value_usd_m"])


def identify_aircraft_family(aircraft_type: str) -> str:
    """Return the family bucket used for adjustments."""
    return shared_identify_aircraft_family(aircraft_type)


def get_usage_adjustment_pct(
    aircraft_type: str,
    flight_hours: int,
    flight_cycles: int,
) -> float:
    """Return the combined usage adjustment percentage as a decimal."""
    family = identify_aircraft_family(aircraft_type)

    if family in {"narrowbody_a320_family", "narrowbody_b737_family"}:
        cycle_penalty = _cycle_penalty(flight_cycles, [15000, 25000, 35000], [0.0, -0.03, -0.06, -0.10])
        hour_penalty = _hour_penalty(flight_hours, [25000, 40000, 55000], [0.0, -0.02, -0.04, -0.07])
    elif family in {"narrowbody_b757_family", "regional_ejet_family"}:
        cycle_penalty = _cycle_penalty(flight_cycles, [14000, 23000, 32000], [0.0, -0.03, -0.055, -0.085])
        hour_penalty = _hour_penalty(flight_hours, [22000, 36000, 50000], [0.0, -0.02, -0.04, -0.06])
    elif family in {"widebody_a350_family", "widebody_b777_family", "widebody_b787_family"}:
        cycle_penalty = _cycle_penalty(flight_cycles, [10000, 18000, 26000], [0.0, -0.015, -0.035, -0.06])
        hour_penalty = _hour_penalty(flight_hours, [28000, 45000, 65000], [0.0, -0.015, -0.03, -0.05])
    else:
        cycle_penalty = _cycle_penalty(flight_cycles, [12000, 22000, 32000], [0.0, -0.02, -0.05, -0.08])
        hour_penalty = _hour_penalty(flight_hours, [25000, 40000, 55000], [0.0, -0.02, -0.04, -0.07])

    return cycle_penalty + hour_penalty


def _cycle_penalty(flight_cycles: int, thresholds: list[int], penalties: list[float]) -> float:
    if flight_cycles <= thresholds[0]:
        return penalties[0]
    if flight_cycles <= thresholds[1]:
        return penalties[1]
    if flight_cycles <= thresholds[2]:
        return penalties[2]
    return penalties[3]


def _hour_penalty(flight_hours: int, thresholds: list[int], penalties: list[float]) -> float:
    if flight_hours <= thresholds[0]:
        return penalties[0]
    if flight_hours <= thresholds[1]:
        return penalties[1]
    if flight_hours <= thresholds[2]:
        return penalties[2]
    return penalties[3]


def get_status_adjustment_pct(status: str) -> float:
    """Return the asset status adjustment."""
    return 0.0 if status == "Active" else -0.15


def get_demand_adjustment_pct(market_demand_score: int) -> float:
    """Return the demand adjustment."""
    mapping = {5: 0.08, 4: 0.04, 3: 0.0, 2: -0.05, 1: -0.10}
    return mapping.get(market_demand_score, 0.0)


def get_lease_adjustment_pct(current_lease_status: str) -> float:
    """Return the lease status adjustment."""
    return 0.05 if current_lease_status == "On Lease" else -0.05


def get_credit_adjustment_pct(operator_credit_score: int | None) -> float:
    """Return the operator credit adjustment."""
    mapping = {5: 0.03, 4: 0.01, 3: 0.0, 2: -0.02, 1: -0.05}
    if operator_credit_score is None:
        return 0.0
    return mapping.get(operator_credit_score, 0.0)


def get_llp_adjustment_pct(llp_remaining_pct: float) -> float:
    """Return the LLP remaining adjustment."""
    if llp_remaining_pct >= 80:
        return 0.0
    if llp_remaining_pct >= 60:
        return -0.03
    if llp_remaining_pct >= 40:
        return -0.07
    if llp_remaining_pct >= 20:
        return -0.12
    return -0.18


def get_shop_visit_adjustment_pct(next_shop_visit_years: float) -> float:
    """Return the next shop visit adjustment."""
    if next_shop_visit_years > 5:
        return 0.0
    if next_shop_visit_years >= 3:
        return -0.02
    if next_shop_visit_years >= 2:
        return -0.05
    if next_shop_visit_years >= 1:
        return -0.08
    return -0.12


def get_maintenance_adjustment_pct(
    llp_remaining_pct: float,
    next_shop_visit_years: float,
) -> float:
    """Return the combined maintenance adjustment."""
    return get_llp_adjustment_pct(llp_remaining_pct) + get_shop_visit_adjustment_pct(
        next_shop_visit_years
    )


def get_family_calibration_pct(aircraft_type: str) -> float:
    """Return a calibration adjustment by aircraft family."""
    family = identify_aircraft_family(aircraft_type)
    mapping = {
        "narrowbody_a320_family": 0.02,
        "narrowbody_b737_family": 0.015,
        "narrowbody_b757_family": -0.01,
        "regional_ejet_family": 0.01,
        "widebody_a330_family": 0.005,
        "widebody_a350_family": 0.04,
        "widebody_b767_family": 0.0,
        "widebody_b777_family": 0.025,
        "widebody_b787_family": 0.035,
        "very_large_b747_family": -0.05,
        "very_large_a380_family": -0.04,
        "other": 0.0,
    }
    return mapping.get(family, 0.0)


def calculate_depreciation_value(
    aircraft_type: str,
    age_years: float,
    flight_hours: int,
    flight_cycles: int,
    status: str,
    market_demand_score: int,
    current_lease_status: str,
    llp_remaining_pct: float,
    next_shop_visit_years: float,
    base_values_df: pd.DataFrame,
    operator_credit_score: int | None = None,
    engine_adjustment: dict | None = None,
    market_trend: dict | None = None,
) -> dict:
    """Calculate the simplified depreciation-based value in USD millions."""
    age_band = get_age_band(age_years)
    base_value = lookup_base_value(aircraft_type, age_band, base_values_df)

    usage_adj_pct = get_usage_adjustment_pct(aircraft_type, flight_hours, flight_cycles)
    status_adj_pct = get_status_adjustment_pct(status)
    demand_adj_pct = get_demand_adjustment_pct(market_demand_score)
    lease_adj_pct = get_lease_adjustment_pct(current_lease_status)
    credit_adj_pct = get_credit_adjustment_pct(operator_credit_score)
    maintenance_adj_pct = get_maintenance_adjustment_pct(
        llp_remaining_pct,
        next_shop_visit_years,
    )
    family_calibration_pct = get_family_calibration_pct(aircraft_type)
    engine_adj_pct = 0.0 if engine_adjustment is None else float(engine_adjustment["value_adj_pct"])
    market_trend_adj_pct = 0.0 if market_trend is None else float(market_trend["value_trend_pct"])

    total_adjustment_pct = (
        usage_adj_pct
        + status_adj_pct
        + demand_adj_pct
        + lease_adj_pct
        + credit_adj_pct
        + maintenance_adj_pct
        + family_calibration_pct
        + engine_adj_pct
        + market_trend_adj_pct
    )
    final_value = max(base_value * (1 + total_adjustment_pct), 0.0)

    return {
        "base_value": base_value,
        "age_band": age_band,
        "usage_adj_pct": usage_adj_pct,
        "status_adj_pct": status_adj_pct,
        "demand_adj_pct": demand_adj_pct,
        "lease_adj_pct": lease_adj_pct,
        "credit_adj_pct": credit_adj_pct,
        "maintenance_adj_pct": maintenance_adj_pct,
        "family_calibration_pct": family_calibration_pct,
        "engine_adj_pct": engine_adj_pct,
        "market_trend_adj_pct": market_trend_adj_pct,
        "total_adj_pct": total_adjustment_pct,
        "final_value": final_value,
    }


def default_lrf_by_type(aircraft_type: str) -> float:
    """Return the default LRF by aircraft family."""
    family = identify_aircraft_family(aircraft_type)
    mapping = {
        "narrowbody_a320_family": 0.0075,
        "narrowbody_b737_family": 0.0075,
        "narrowbody_b757_family": 0.0073,
        "regional_ejet_family": 0.0080,
        "widebody_a330_family": 0.0065,
        "widebody_a350_family": 0.0060,
        "widebody_b767_family": 0.0066,
        "widebody_b777_family": 0.0060,
        "widebody_b787_family": 0.0061,
        "very_large_b747_family": 0.0055,
        "very_large_a380_family": 0.0050,
        "other": 0.0070,
    }
    return mapping.get(family, 0.0070)


def calculate_lrf_value(
    monthly_lease_rate_usd: float,
    lrf_pct: float,
    status: str,
    current_lease_status: str,
    operator_credit_score: int | None,
    llp_remaining_pct: float,
    next_shop_visit_years: float,
    engine_adjustment: dict | None = None,
    market_trend: dict | None = None,
) -> dict:
    """Calculate LRF-based value in USD millions."""
    if monthly_lease_rate_usd <= 0:
        raise ValueError("Monthly lease rate must be greater than zero.")
    if lrf_pct <= 0:
        raise ValueError("LRF must be greater than zero.")

    raw_lrf_value_m = monthly_lease_rate_usd / lrf_pct / 1_000_000
    maintenance_adj_pct = get_maintenance_adjustment_pct(
        llp_remaining_pct,
        next_shop_visit_years,
    )
    status_adj_pct = get_status_adjustment_pct(status)
    lease_adj_pct = get_lease_adjustment_pct(current_lease_status)
    credit_adj_pct = get_credit_adjustment_pct(operator_credit_score)
    engine_adj_pct = 0.0 if engine_adjustment is None else float(engine_adjustment["value_adj_pct"])
    market_trend_adj_pct = 0.0 if market_trend is None else float(market_trend["lease_rate_trend_pct"])
    total_adjustment_pct = (
        maintenance_adj_pct
        + status_adj_pct
        + lease_adj_pct
        + credit_adj_pct
        + engine_adj_pct
        + market_trend_adj_pct
    )
    adjusted_lrf_value_m = max(raw_lrf_value_m * (1 + total_adjustment_pct), 0.0)

    return {
        "raw_lrf_value_m": raw_lrf_value_m,
        "adjusted_lrf_value_m": adjusted_lrf_value_m,
        "lrf_used": lrf_pct,
        "maintenance_adj_pct": maintenance_adj_pct,
        "status_adj_pct": status_adj_pct,
        "lease_adj_pct": lease_adj_pct,
        "credit_adj_pct": credit_adj_pct,
        "engine_adj_pct": engine_adj_pct,
        "market_trend_adj_pct": market_trend_adj_pct,
        "final_value_m": adjusted_lrf_value_m,
    }


def calculate_reference_value(
    depreciation_value_m: float,
    lrf_value_m: float | None,
) -> float:
    """Blend depreciation and LRF values using a simple 50/50 weighting."""
    if lrf_value_m is None:
        return depreciation_value_m
    return (depreciation_value_m * 0.5) + (lrf_value_m * 0.5)
