"""Lease scenario and maintenance reserve calculations for V2."""

from __future__ import annotations

from src.utils import identify_aircraft_family, is_narrowbody


def calculate_lease_npv(
    monthly_lease_rate_usd: float,
    remaining_lease_years: float,
    discount_rate_pct: float,
    residual_value_m: float,
) -> dict:
    """Calculate a simple lease NPV from rent stream plus discounted residual."""
    if monthly_lease_rate_usd <= 0 or remaining_lease_years <= 0:
        return {
            "monthly_lease_rate_usd": monthly_lease_rate_usd,
            "remaining_lease_years": remaining_lease_years,
            "discount_rate_pct": discount_rate_pct,
            "residual_value_m": residual_value_m,
            "lease_cash_flow_npv_m": 0.0,
            "residual_npv_m": 0.0,
            "total_npv_m": 0.0,
        }

    monthly_discount_rate = max(discount_rate_pct / 100.0 / 12.0, 0.000001)
    total_months = max(int(round(remaining_lease_years * 12)), 1)
    lease_cash_flow_npv = 0.0

    for month in range(1, total_months + 1):
        lease_cash_flow_npv += monthly_lease_rate_usd / ((1 + monthly_discount_rate) ** month)

    residual_value_usd = residual_value_m * 1_000_000
    residual_npv = residual_value_usd / ((1 + monthly_discount_rate) ** total_months)

    return {
        "monthly_lease_rate_usd": monthly_lease_rate_usd,
        "remaining_lease_years": remaining_lease_years,
        "discount_rate_pct": discount_rate_pct,
        "residual_value_m": residual_value_m,
        "lease_cash_flow_npv_m": lease_cash_flow_npv / 1_000_000,
        "residual_npv_m": residual_npv / 1_000_000,
        "total_npv_m": (lease_cash_flow_npv + residual_npv) / 1_000_000,
    }


def calculate_maintenance_reserve_proxy(
    aircraft_type: str,
    flight_hours: int,
    flight_cycles: int,
    llp_remaining_pct: float,
    next_shop_visit_years: float,
    engine_multiplier: float,
) -> dict:
    """Estimate a simple monthly maintenance reserve proxy in USD."""
    family = identify_aircraft_family(aircraft_type)

    if family in {"widebody_a350_family", "widebody_b777_family", "widebody_b787_family"}:
        base_reserve = 135000.0
    elif family in {"widebody_a330_family", "widebody_b767_family"}:
        base_reserve = 90000.0
    elif family in {"very_large_b747_family", "very_large_a380_family"}:
        base_reserve = 160000.0
    elif is_narrowbody(aircraft_type):
        base_reserve = 32000.0
    else:
        base_reserve = 50000.0

    utilization_factor = 1.0 + min(flight_hours / 100000, 0.35) + min(flight_cycles / 50000, 0.25)
    llp_factor = 1.0 + max((80 - llp_remaining_pct) / 100, 0.0) * 0.6
    shop_factor = 1.0 + max((5 - next_shop_visit_years) / 5, 0.0) * 0.5
    monthly_reserve_usd = base_reserve * utilization_factor * llp_factor * shop_factor * engine_multiplier

    return {
        "base_reserve_usd": base_reserve,
        "utilization_factor": utilization_factor,
        "llp_factor": llp_factor,
        "shop_factor": shop_factor,
        "engine_multiplier": engine_multiplier,
        "monthly_reserve_usd": monthly_reserve_usd,
        "annual_reserve_usd": monthly_reserve_usd * 12,
    }
