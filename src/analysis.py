"""Shared end-to-end analysis pipeline for single and batch runs."""

from __future__ import annotations

import pandas as pd

from src.explain import build_reasoning_lines
from src.finance import calculate_lease_npv, calculate_maintenance_reserve_proxy
from src.market import get_engine_adjustment, get_market_trend
from src.recommendation import generate_recommendation
from src.risk import calculate_technical_risk
from src.valuation import (
    calculate_depreciation_value,
    calculate_lrf_value,
    calculate_reference_value,
)


def build_analysis_payload(
    aircraft_type: str,
    age_years: float,
    flight_hours: int,
    flight_cycles: int,
    status: str,
    engine_type: str,
    llp_remaining_pct: float,
    next_shop_visit_years: float,
    market_demand_score: int,
    monthly_lease_rate_usd: float,
    lrf_pct: float,
    current_lease_status: str,
    operator_credit_score: int,
    remaining_lease_years: float,
    discount_rate_pct: float,
    residual_value_pct_of_reference: float,
    base_values_df: pd.DataFrame,
    engine_adjustments_df: pd.DataFrame,
    market_trends_df: pd.DataFrame,
) -> dict:
    """Run the V2 asset screening pipeline and return structured outputs."""
    engine_adjustment = get_engine_adjustment(
        aircraft_type=aircraft_type,
        engine_type=engine_type,
        engine_df=engine_adjustments_df,
    )
    market_trend = get_market_trend(aircraft_type=aircraft_type, trend_df=market_trends_df)

    depreciation_result = calculate_depreciation_value(
        aircraft_type=aircraft_type,
        age_years=age_years,
        flight_hours=flight_hours,
        flight_cycles=flight_cycles,
        status=status,
        market_demand_score=market_demand_score,
        current_lease_status=current_lease_status,
        llp_remaining_pct=llp_remaining_pct,
        next_shop_visit_years=next_shop_visit_years,
        base_values_df=base_values_df,
        operator_credit_score=operator_credit_score,
        engine_adjustment=engine_adjustment,
        market_trend=market_trend,
    )

    lrf_result = None
    if monthly_lease_rate_usd > 0:
        lrf_result = calculate_lrf_value(
            monthly_lease_rate_usd=monthly_lease_rate_usd,
            lrf_pct=lrf_pct,
            status=status,
            current_lease_status=current_lease_status,
            operator_credit_score=operator_credit_score,
            llp_remaining_pct=llp_remaining_pct,
            next_shop_visit_years=next_shop_visit_years,
            engine_adjustment=engine_adjustment,
            market_trend=market_trend,
        )

    risk_result = calculate_technical_risk(
        aircraft_type=aircraft_type,
        age_years=age_years,
        flight_hours=flight_hours,
        flight_cycles=flight_cycles,
        llp_remaining_pct=llp_remaining_pct,
        next_shop_visit_years=next_shop_visit_years,
        status=status,
        engine_risk_adj=engine_adjustment["risk_adj_score"],
    )

    reference_value_m = calculate_reference_value(
        depreciation_value_m=depreciation_result["final_value"],
        lrf_value_m=lrf_result["final_value_m"] if lrf_result else None,
    )
    residual_value_m = reference_value_m * (residual_value_pct_of_reference / 100.0)

    lease_npv_result = calculate_lease_npv(
        monthly_lease_rate_usd=monthly_lease_rate_usd,
        remaining_lease_years=remaining_lease_years,
        discount_rate_pct=discount_rate_pct,
        residual_value_m=residual_value_m,
    )
    reserve_result = calculate_maintenance_reserve_proxy(
        aircraft_type=aircraft_type,
        flight_hours=flight_hours,
        flight_cycles=flight_cycles,
        llp_remaining_pct=llp_remaining_pct,
        next_shop_visit_years=next_shop_visit_years,
        engine_multiplier=engine_adjustment["maintenance_reserve_multiplier"],
    )

    recommendation_result = generate_recommendation(
        aircraft_type=aircraft_type,
        reference_value_m=reference_value_m,
        technical_risk_label=risk_result["risk_label"],
        technical_risk_score=risk_result["total_score"],
        market_demand_score=market_demand_score,
        status=status,
        current_lease_status=current_lease_status,
        llp_remaining_pct=llp_remaining_pct,
        next_shop_visit_years=next_shop_visit_years,
        lease_npv_m=lease_npv_result["total_npv_m"],
        maintenance_reserve_monthly_usd=reserve_result["monthly_reserve_usd"],
    )

    inputs = {
        "aircraft_type": aircraft_type,
        "age_years": age_years,
        "flight_hours": flight_hours,
        "flight_cycles": flight_cycles,
        "status": status,
        "engine_type": engine_type,
        "llp_remaining_pct": llp_remaining_pct,
        "next_shop_visit_years": next_shop_visit_years,
        "market_demand_score": market_demand_score,
        "monthly_lease_rate_usd": monthly_lease_rate_usd,
        "lrf_pct": lrf_pct,
        "current_lease_status": current_lease_status,
        "operator_credit_score": operator_credit_score,
        "remaining_lease_years": remaining_lease_years,
        "discount_rate_pct": discount_rate_pct,
        "residual_value_pct_of_reference": residual_value_pct_of_reference,
    }

    reasoning_lines = build_reasoning_lines(
        inputs=inputs,
        depreciation_result=depreciation_result,
        lrf_result=lrf_result,
        risk_result=risk_result,
        recommendation_result=recommendation_result,
        engine_adjustment=engine_adjustment,
        market_trend=market_trend,
        lease_npv_result=lease_npv_result,
        reserve_result=reserve_result,
    )

    return {
        "inputs": inputs,
        "engine_adjustment": engine_adjustment,
        "market_trend": market_trend,
        "depreciation_result": depreciation_result,
        "lrf_result": lrf_result,
        "risk_result": risk_result,
        "reference_value_m": reference_value_m,
        "lease_npv_result": lease_npv_result,
        "reserve_result": reserve_result,
        "recommendation_result": recommendation_result,
        "reasoning_lines": reasoning_lines,
    }
