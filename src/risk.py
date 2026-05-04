"""Technical risk scoring logic for the aircraft asset screening tool."""

from __future__ import annotations

from src.utils import identify_aircraft_family, is_narrowbody


def calculate_technical_risk(
    aircraft_type: str,
    age_years: float,
    flight_hours: int,
    flight_cycles: int,
    llp_remaining_pct: float,
    next_shop_visit_years: float,
    status: str,
    engine_risk_adj: int = 0,
) -> dict:
    """Calculate technical risk score, label, and breakdown."""
    breakdown = {
        "age": _score_age(age_years),
        "flight_hours": _score_flight_hours(aircraft_type, flight_hours),
        "flight_cycles": _score_flight_cycles(aircraft_type, flight_cycles),
        "llp_remaining": _score_llp(llp_remaining_pct),
        "next_shop_visit": _score_shop_visit(next_shop_visit_years),
        "status": 0 if status == "Active" else 2,
        "engine": max(engine_risk_adj, 0),
    }
    total_score = sum(breakdown.values())

    if total_score <= 4:
        risk_label = "Low"
    elif total_score <= 9:
        risk_label = "Medium"
    else:
        risk_label = "High"

    return {
        "total_score": total_score,
        "risk_label": risk_label,
        "score_breakdown": breakdown,
    }


def _score_age(age_years: float) -> int:
    if age_years <= 5:
        return 0
    if age_years <= 10:
        return 1
    if age_years <= 15:
        return 2
    if age_years <= 20:
        return 3
    return 4


def _score_flight_hours(aircraft_type: str, flight_hours: int) -> int:
    family = identify_aircraft_family(aircraft_type)
    if family in {"widebody_a350_family", "widebody_b777_family", "widebody_b787_family"}:
        if flight_hours <= 30000:
            return 0
        if flight_hours <= 50000:
            return 1
        if flight_hours <= 70000:
            return 2
        return 3

    if flight_hours <= 25000:
        return 0
    if flight_hours <= 40000:
        return 1
    if flight_hours <= 55000:
        return 2
    return 3


def _score_flight_cycles(aircraft_type: str, flight_cycles: int) -> int:
    if is_narrowbody(aircraft_type):
        if flight_cycles <= 15000:
            return 0
        if flight_cycles <= 25000:
            return 1
        if flight_cycles <= 35000:
            return 2
        return 3

    if flight_cycles <= 12000:
        return 0
    if flight_cycles <= 22000:
        return 1
    if flight_cycles <= 32000:
        return 2
    return 3


def _score_llp(llp_remaining_pct: float) -> int:
    if llp_remaining_pct >= 80:
        return 0
    if llp_remaining_pct >= 60:
        return 1
    if llp_remaining_pct >= 40:
        return 2
    if llp_remaining_pct >= 20:
        return 3
    return 4


def _score_shop_visit(next_shop_visit_years: float) -> int:
    if next_shop_visit_years > 5:
        return 0
    if next_shop_visit_years >= 3:
        return 1
    if next_shop_visit_years >= 2:
        return 2
    if next_shop_visit_years >= 1:
        return 3
    return 4
