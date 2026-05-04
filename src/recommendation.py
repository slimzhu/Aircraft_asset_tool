"""Recommendation rules for the aircraft asset screening tool."""

from __future__ import annotations

from src.utils import identify_aircraft_family, is_narrowbody


def get_reserve_thresholds(aircraft_type: str) -> dict[str, float]:
    """Return family-aware monthly reserve thresholds for recommendation rules."""
    family = identify_aircraft_family(aircraft_type)

    if family in {"very_large_b747_family", "very_large_a380_family"}:
        return {"watch_ceiling": 260000.0, "pass_floor": 420000.0}
    if family in {"widebody_a350_family", "widebody_b777_family", "widebody_b787_family"}:
        return {"watch_ceiling": 230000.0, "pass_floor": 380000.0}
    if family in {"widebody_a330_family", "widebody_b767_family"}:
        return {"watch_ceiling": 160000.0, "pass_floor": 280000.0}
    if is_narrowbody(aircraft_type):
        return {"watch_ceiling": 90000.0, "pass_floor": 150000.0}
    return {"watch_ceiling": 110000.0, "pass_floor": 180000.0}


def generate_recommendation(
    aircraft_type: str,
    reference_value_m: float,
    technical_risk_label: str,
    technical_risk_score: int,
    market_demand_score: int,
    status: str,
    current_lease_status: str,
    llp_remaining_pct: float,
    next_shop_visit_years: float,
    lease_npv_m: float = 0.0,
    maintenance_reserve_monthly_usd: float = 0.0,
) -> dict:
    """Generate a BUY / WATCH / PASS recommendation using simple rules."""
    reserve_thresholds = get_reserve_thresholds(aircraft_type)

    if (
        technical_risk_label == "High"
        or (status == "Stored" and market_demand_score <= 2)
        or llp_remaining_pct < 20
        or next_shop_visit_years < 1
        or reference_value_m <= 10
        or maintenance_reserve_monthly_usd >= reserve_thresholds["pass_floor"]
    ):
        return {
            "recommendation": "PASS",
            "summary_reason": (
                "Risk is elevated, marketability is weak, or near-term technical exposure "
                "is too heavy for a screening-level positive view."
            ),
            "reserve_thresholds": reserve_thresholds,
        }

    if (
        technical_risk_label == "Low"
        and technical_risk_score <= 4
        and market_demand_score >= 4
        and status == "Active"
        and current_lease_status == "On Lease"
        and llp_remaining_pct >= 60
        and next_shop_visit_years >= 2
        and lease_npv_m >= reference_value_m * 0.9
        and maintenance_reserve_monthly_usd <= reserve_thresholds["watch_ceiling"]
    ):
        return {
            "recommendation": "BUY",
            "summary_reason": (
                "Demand, operating status, and technical condition are supportive for "
                "a favorable first-pass screen."
            ),
            "reserve_thresholds": reserve_thresholds,
        }

    return {
        "recommendation": "WATCH",
        "summary_reason": (
            "The asset has some supportive characteristics, but further diligence is "
            "needed before reaching a stronger view."
        ),
        "reserve_thresholds": reserve_thresholds,
    }
