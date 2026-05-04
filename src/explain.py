"""Explainability helpers for the aircraft asset screening tool."""

from __future__ import annotations

from src.utils import format_pct


def build_reasoning_lines(
    inputs: dict,
    depreciation_result: dict,
    lrf_result: dict | None,
    risk_result: dict,
    recommendation_result: dict,
    engine_adjustment: dict | None = None,
    market_trend: dict | None = None,
    lease_npv_result: dict | None = None,
    reserve_result: dict | None = None,
) -> list[str]:
    """Build concise reasoning bullets for the final result."""
    lines: list[str] = []

    lines.append(
        f"Aircraft is in the {depreciation_result['age_band']} age band with a base screening value "
        f"of USD {depreciation_result['base_value']:.1f}M."
    )

    usage_adj = depreciation_result["usage_adj_pct"]
    if usage_adj < 0:
        lines.append(
            f"Utilization drives a {format_pct(usage_adj)} valuation adjustment, reflecting flight hour and cycle exposure."
        )
    else:
        lines.append("Utilization remains within the most supportive screening thresholds.")

    if inputs["llp_remaining_pct"] < 40:
        lines.append("LLP remaining is below 40%, which increases maintenance burden materially.")
    elif inputs["llp_remaining_pct"] < 80:
        lines.append("LLP remaining is moderate and creates some maintenance-driven value pressure.")
    else:
        lines.append("LLP remaining is healthy and does not materially pressure value.")

    if inputs["next_shop_visit_years"] < 2:
        lines.append("Next shop visit is within 2 years, increasing near-term technical exposure.")
    elif inputs["next_shop_visit_years"] <= 5:
        lines.append("Next shop visit falls in the medium term and warrants normal diligence.")
    else:
        lines.append("Next shop visit timing is not an immediate technical concern.")

    if inputs["status"] == "Stored":
        lines.append("Stored status reduces marketability and weakens asset liquidity.")
    else:
        lines.append("Active operating status supports marketability versus a stored asset.")

    if inputs["current_lease_status"] == "On Lease":
        lines.append("Current lease placement supports near-term cash flow visibility.")
    else:
        lines.append("Off-lease status weakens near-term placement visibility.")

    demand_score = inputs["market_demand_score"]
    if demand_score >= 4:
        lines.append("Market demand is supportive and improves valuation resilience.")
    elif demand_score == 3:
        lines.append("Market demand is balanced and does not materially change the screening view.")
    else:
        lines.append("Weak market demand reduces confidence in value support.")

    if lrf_result is not None:
        lines.append(
            f"Lease-rate-based value references USD {lrf_result['final_value_m']:.1f}M using an LRF of {lrf_result['lrf_used']:.4f}."
        )

    if engine_adjustment is not None:
        if engine_adjustment["matched"]:
            lines.append(
                f"Engine assumption matched {engine_adjustment['engine_pattern']}, contributing a {format_pct(engine_adjustment['value_adj_pct'])} value adjustment."
            )
        else:
            lines.append("No engine-specific mapping was found, so a neutral engine assumption was used.")

    if market_trend is not None:
        lines.append(
            f"Market trend dashboard tags this family as {market_trend['demand_outlook']} with commentary: {market_trend['commentary']}."
        )

    if lease_npv_result is not None and lease_npv_result["total_npv_m"] > 0:
        lines.append(
            f"Lease scenario NPV is USD {lease_npv_result['total_npv_m']:.1f}M based on the entered lease term and discount rate."
        )

    if reserve_result is not None:
        lines.append(
            f"Maintenance reserve proxy is approximately USD {reserve_result['monthly_reserve_usd']:,.0f} per month."
        )

    lines.append(
        f"Technical risk is assessed as {risk_result['risk_label']} with a total score of {risk_result['total_score']}."
    )
    lines.append(recommendation_result["summary_reason"])

    return lines
