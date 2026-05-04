"""Streamlit entry point for the aircraft asset screening tool."""

from __future__ import annotations

from io import StringIO
from pathlib import Path

import pandas as pd
import streamlit as st

from src.analysis import build_analysis_payload
from src.batch import run_batch_analysis, validate_batch_columns
from src.market import load_engine_adjustments, load_market_trends
from src.utils import format_pct, format_usd, format_usd_millions, identify_aircraft_family
from src.valuation import default_lrf_by_type, load_base_values
from src.web_review import (
    run_ai_transaction_review,
    run_live_market_summary,
    run_web_reasonability_review,
)

BASE_VALUE_CSV = Path("data/aircraft_base_values.csv")
ENGINE_ADJUSTMENT_CSV = Path("data/engine_adjustments.csv")
MARKET_TRENDS_CSV = Path("data/market_trends.csv")
SAMPLE_BATCH_CSV = Path("data/sample_batch_input.csv")


@st.cache_data
def get_base_values() -> pd.DataFrame:
    """Load and cache base value assumptions."""
    return load_base_values(str(BASE_VALUE_CSV))


@st.cache_data
def get_engine_adjustments() -> pd.DataFrame:
    """Load and cache engine assumptions."""
    return load_engine_adjustments(str(ENGINE_ADJUSTMENT_CSV))


@st.cache_data
def get_market_trends() -> pd.DataFrame:
    """Load and cache market trend assumptions."""
    return load_market_trends(str(MARKET_TRENDS_CSV))


@st.cache_data
def get_sample_batch_csv() -> str:
    """Return the sample batch input CSV as text."""
    return SAMPLE_BATCH_CSV.read_text(encoding="utf-8")


def render_metric(label: str, value: str) -> None:
    """Render a labeled metric in a standard Streamlit metric box."""
    st.metric(label, value)


def run_single_analysis(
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
    """Run the shared single-aircraft analysis pipeline."""
    return build_analysis_payload(
        aircraft_type=aircraft_type,
        age_years=age_years,
        flight_hours=flight_hours,
        flight_cycles=flight_cycles,
        status=status,
        engine_type=engine_type,
        llp_remaining_pct=llp_remaining_pct,
        next_shop_visit_years=next_shop_visit_years,
        market_demand_score=market_demand_score,
        monthly_lease_rate_usd=monthly_lease_rate_usd,
        lrf_pct=lrf_pct,
        current_lease_status=current_lease_status,
        operator_credit_score=operator_credit_score,
        remaining_lease_years=remaining_lease_years,
        discount_rate_pct=discount_rate_pct,
        residual_value_pct_of_reference=residual_value_pct_of_reference,
        base_values_df=base_values_df,
        engine_adjustments_df=engine_adjustments_df,
        market_trends_df=market_trends_df,
    )


def render_single_results(analysis_payload: dict) -> None:
    """Render single-aircraft analysis outputs."""
    depreciation_result = analysis_payload["depreciation_result"]
    lrf_result = analysis_payload["lrf_result"]
    risk_result = analysis_payload["risk_result"]
    reference_value_m = analysis_payload["reference_value_m"]
    recommendation_result = analysis_payload["recommendation_result"]
    reasoning_lines = analysis_payload["reasoning_lines"]
    engine_adjustment = analysis_payload["engine_adjustment"]
    market_trend = analysis_payload["market_trend"]
    lease_npv_result = analysis_payload["lease_npv_result"]
    reserve_result = analysis_payload["reserve_result"]

    st.subheader("Results")
    result_cols = st.columns(6)
    with result_cols[0]:
        render_metric("Depreciation Value", format_usd_millions(depreciation_result["final_value"]))
    with result_cols[1]:
        render_metric("LRF Value", format_usd_millions(lrf_result["final_value_m"] if lrf_result else None))
    with result_cols[2]:
        render_metric("Reference Value", format_usd_millions(reference_value_m))
    with result_cols[3]:
        render_metric("Lease NPV", format_usd_millions(lease_npv_result["total_npv_m"]))
    with result_cols[4]:
        render_metric("Tech Risk", f"{risk_result['risk_label']} ({risk_result['total_score']})")
    with result_cols[5]:
        render_metric("Recommendation", recommendation_result["recommendation"])

    v2_cols = st.columns(4)
    with v2_cols[0]:
        render_metric("Monthly Reserve Proxy", format_usd(reserve_result["monthly_reserve_usd"]))
    with v2_cols[1]:
        render_metric("Engine Assumption", engine_adjustment["engine_pattern"])
    with v2_cols[2]:
        render_metric("Trend Outlook", market_trend["demand_outlook"])
    with v2_cols[3]:
        render_metric("Trend Value Adj.", format_pct(market_trend["value_trend_pct"]))

    with st.expander("Valuation Breakdown", expanded=True):
        depreciation_breakdown = pd.DataFrame(
            [
                {"Item": "Base Value", "Value": format_usd_millions(depreciation_result["base_value"])},
                {"Item": "Age Band", "Value": depreciation_result["age_band"]},
                {"Item": "Usage Adjustment", "Value": format_pct(depreciation_result["usage_adj_pct"])},
                {"Item": "Status Adjustment", "Value": format_pct(depreciation_result["status_adj_pct"])},
                {"Item": "Demand Adjustment", "Value": format_pct(depreciation_result["demand_adj_pct"])},
                {"Item": "Lease Adjustment", "Value": format_pct(depreciation_result["lease_adj_pct"])},
                {"Item": "Credit Adjustment", "Value": format_pct(depreciation_result["credit_adj_pct"])},
                {"Item": "Maintenance Adjustment", "Value": format_pct(depreciation_result["maintenance_adj_pct"])},
                {"Item": "Family Calibration", "Value": format_pct(depreciation_result["family_calibration_pct"])},
                {"Item": "Engine Adjustment", "Value": format_pct(depreciation_result["engine_adj_pct"])},
                {"Item": "Market Trend Adjustment", "Value": format_pct(depreciation_result["market_trend_adj_pct"])},
                {"Item": "Total Adjustment", "Value": format_pct(depreciation_result["total_adj_pct"])},
            ]
        )
        st.dataframe(depreciation_breakdown, use_container_width=True, hide_index=True)

        if lrf_result:
            lrf_breakdown = pd.DataFrame(
                [
                    {"Item": "Raw LRF Value", "Value": format_usd_millions(lrf_result["raw_lrf_value_m"])},
                    {"Item": "LRF Used", "Value": f"{lrf_result['lrf_used']:.4f}"},
                    {"Item": "Maintenance Adjustment", "Value": format_pct(lrf_result["maintenance_adj_pct"])},
                    {"Item": "Status Adjustment", "Value": format_pct(lrf_result["status_adj_pct"])},
                    {"Item": "Lease Adjustment", "Value": format_pct(lrf_result["lease_adj_pct"])},
                    {"Item": "Credit Adjustment", "Value": format_pct(lrf_result["credit_adj_pct"])},
                    {"Item": "Engine Adjustment", "Value": format_pct(lrf_result["engine_adj_pct"])},
                    {"Item": "Market Trend Adjustment", "Value": format_pct(lrf_result["market_trend_adj_pct"])},
                    {"Item": "Adjusted LRF Value", "Value": format_usd_millions(lrf_result["final_value_m"])},
                ]
            )
            st.dataframe(lrf_breakdown, use_container_width=True, hide_index=True)

    with st.expander("V2 Lease / Reserve Detail", expanded=True):
        lease_df = pd.DataFrame(
            [
                {"Item": "Lease Cash Flow NPV", "Value": format_usd_millions(lease_npv_result["lease_cash_flow_npv_m"])},
                {"Item": "Residual NPV", "Value": format_usd_millions(lease_npv_result["residual_npv_m"])},
                {"Item": "Total Lease NPV", "Value": format_usd_millions(lease_npv_result["total_npv_m"])},
                {"Item": "Base Reserve", "Value": format_usd(reserve_result["base_reserve_usd"])},
                {"Item": "Monthly Reserve Proxy", "Value": format_usd(reserve_result["monthly_reserve_usd"])},
                {"Item": "Annual Reserve Proxy", "Value": format_usd(reserve_result["annual_reserve_usd"])},
                {"Item": "Engine Reserve Multiplier", "Value": f"{reserve_result['engine_multiplier']:.2f}x"},
            ]
        )
        st.dataframe(lease_df, use_container_width=True, hide_index=True)

    with st.expander("Risk Breakdown", expanded=False):
        risk_breakdown = pd.DataFrame(
            [
                {"Driver": key.replace("_", " ").title(), "Score": value}
                for key, value in risk_result["score_breakdown"].items()
            ]
        )
        st.dataframe(risk_breakdown, use_container_width=True, hide_index=True)

    st.subheader("Reasoning")
    for line in reasoning_lines:
        st.write(f"- {line}")


def render_web_review(analysis_payload: dict) -> None:
    """Render the optional web-backed LLM review block."""
    st.subheader("LLM Reasonability Review")
    st.caption(
        "This optional step searches public web sources and asks the configured LLM to "
        "challenge whether the conclusion looks directionally reasonable."
    )

    if st.button("Run Web-Backed LLM Review"):
        with st.spinner("Searching public sources and asking the LLM to review the conclusion..."):
            st.session_state["web_review_payload"] = run_web_reasonability_review(
                inputs=analysis_payload["inputs"],
                depreciation_result=analysis_payload["depreciation_result"],
                lrf_result=analysis_payload["lrf_result"],
                risk_result=analysis_payload["risk_result"],
                recommendation_result=analysis_payload["recommendation_result"],
                reasoning_lines=analysis_payload["reasoning_lines"],
                market_trend=analysis_payload["market_trend"],
            )

    web_review_payload = st.session_state.get("web_review_payload")
    if web_review_payload is None:
        return

    if web_review_payload.get("success"):
        st.success(
            f"LLM review completed via {web_review_payload['provider']} "
            f"({web_review_payload['model']})."
        )
        st.markdown(web_review_payload["review_text"])
    else:
        st.warning(web_review_payload.get("error", "Web-backed review did not complete."))

    market_summary_payload = web_review_payload.get("market_summary")
    if market_summary_payload is not None:
        with st.expander("Live Market Summary Used In Review", expanded=False):
            if market_summary_payload.get("success"):
                st.markdown(market_summary_payload.get("summary_text", ""))
            else:
                st.warning(market_summary_payload.get("error", "Live market summary was not available."))

    with st.expander("Web Evidence Used", expanded=False):
        evidence = web_review_payload.get("evidence", [])
        if not evidence:
            st.write("No evidence snippets were captured.")
        else:
            for item in evidence:
                st.markdown(
                    f"- [{item['title']}]({item['url']})  \n"
                    f"  Query: `{item['query']}`  \n"
                    f"  Snippet: {item['snippet'] or 'No snippet returned.'}"
                )

    if market_summary_payload is not None:
        with st.expander("Market Summary Evidence", expanded=False):
            evidence = market_summary_payload.get("evidence", [])
            if not evidence:
                st.write("No market-summary evidence snippets were captured.")
            else:
                for item in evidence:
                    st.markdown(
                        f"- [{item['title']}]({item['url']})  \n"
                        f"  Query: `{item['query']}`  \n"
                        f"  Snippet: {item['snippet'] or 'No snippet returned.'}"
                    )


def render_ai_transaction_review(analysis_payload: dict) -> None:
    """Render the AI second-pass transaction review block."""
    st.subheader("AI Deep Transaction Review")
    st.caption(
        "This optional step asks the configured LLM to challenge the rule-based "
        "recommendation like an investment committee reviewer. It supports analyst "
        "judgment; it does not replace appraisal, technical due diligence, or pricing work."
    )

    include_web_evidence = st.checkbox(
        "Include public web evidence in AI review",
        value=True,
        help=(
            "When enabled, the app searches public snippets and passes them to the LLM. "
            "This requires internet access and should be treated as weak supporting evidence."
        ),
    )

    if st.button("Run AI Deep Transaction Review"):
        with st.spinner("Asking the configured LLM to challenge the screening view..."):
            st.session_state["ai_transaction_review_payload"] = run_ai_transaction_review(
                inputs=analysis_payload["inputs"],
                depreciation_result=analysis_payload["depreciation_result"],
                lrf_result=analysis_payload["lrf_result"],
                risk_result=analysis_payload["risk_result"],
                recommendation_result=analysis_payload["recommendation_result"],
                reasoning_lines=analysis_payload["reasoning_lines"],
                market_trend=analysis_payload["market_trend"],
                lease_npv_result=analysis_payload["lease_npv_result"],
                reserve_result=analysis_payload["reserve_result"],
                include_web_evidence=include_web_evidence,
            )

    ai_review_payload = st.session_state.get("ai_transaction_review_payload")
    if ai_review_payload is None:
        return

    if ai_review_payload.get("success"):
        st.success(
            f"AI transaction review completed via {ai_review_payload['provider']} "
            f"({ai_review_payload['model']})."
        )
        st.markdown(ai_review_payload["review_text"])
    else:
        st.warning(ai_review_payload.get("error", "AI transaction review did not complete."))

    market_summary_payload = ai_review_payload.get("market_summary")
    if market_summary_payload is not None:
        with st.expander("Live Market Summary Used In AI Review", expanded=False):
            if market_summary_payload.get("success"):
                st.markdown(market_summary_payload.get("summary_text", ""))
            else:
                st.warning(market_summary_payload.get("error", "Live market summary was not available."))

    with st.expander("AI Review Evidence", expanded=False):
        evidence = ai_review_payload.get("evidence", [])
        if not evidence:
            st.write("No web evidence snippets were included.")
        else:
            for item in evidence:
                st.markdown(
                    f"- [{item['title']}]({item['url']})  \n"
                    f"  Query: `{item['query']}`  \n"
                    f"  Snippet: {item['snippet'] or 'No snippet returned.'}"
                )


def render_batch_tab(
    base_values_df: pd.DataFrame,
    engine_adjustments_df: pd.DataFrame,
    market_trends_df: pd.DataFrame,
) -> None:
    """Render the batch CSV analysis workflow."""
    st.subheader("Batch Analysis from CSV")
    st.caption(
        "Upload a CSV with V2 input columns to screen multiple aircraft and export the result table."
    )

    st.download_button(
        label="Download Sample Batch CSV",
        data=get_sample_batch_csv(),
        file_name="sample_batch_input.csv",
        mime="text/csv",
    )

    uploaded_file = st.file_uploader("Upload Batch Input CSV", type=["csv"])
    if uploaded_file is None:
        return

    batch_df = pd.read_csv(uploaded_file)
    missing_columns = validate_batch_columns(batch_df)
    if missing_columns:
        st.error(f"Missing required columns: {', '.join(missing_columns)}")
        return

    st.dataframe(batch_df.head(10), use_container_width=True, hide_index=True)

    if st.button("Run Batch Screening"):
        with st.spinner("Running batch screening across uploaded aircraft..."):
            batch_result_df = run_batch_analysis(
                batch_df=batch_df,
                base_values_df=base_values_df,
                engine_adjustments_df=engine_adjustments_df,
                market_trends_df=market_trends_df,
            )
            st.session_state["batch_result_df"] = batch_result_df

    batch_result_df = st.session_state.get("batch_result_df")
    if batch_result_df is None:
        return

    st.subheader("Batch Output")
    st.dataframe(batch_result_df, use_container_width=True, hide_index=True)
    csv_buffer = StringIO()
    batch_result_df.to_csv(csv_buffer, index=False)
    st.download_button(
        label="Download Batch Results",
        data=csv_buffer.getvalue(),
        file_name="batch_screening_results.csv",
        mime="text/csv",
    )


def render_market_dashboard(
    market_trends_df: pd.DataFrame,
    engine_adjustments_df: pd.DataFrame,
    base_values_df: pd.DataFrame,
) -> None:
    """Render a simple market trend dashboard."""
    st.subheader("Market Trend Dashboard")
    st.caption(
        "Hybrid dashboard: static family assumptions plus an optional live web-updated "
        "market summary generated through the DeepSeek review chain."
    )

    chart_df = market_trends_df.set_index("aircraft_family")[
        ["lease_rate_trend_pct", "value_trend_pct"]
    ]
    st.bar_chart(chart_df)

    left_col, right_col = st.columns(2)
    with left_col:
        st.markdown("**Family Trends**")
        st.dataframe(market_trends_df, use_container_width=True, hide_index=True)
    with right_col:
        st.markdown("**Engine Assumptions**")
        st.dataframe(engine_adjustments_df, use_container_width=True, hide_index=True)

    st.markdown("**Live Market Summary**")
    aircraft_options = sorted(base_values_df["aircraft_type"].unique().tolist())
    selected_aircraft = st.selectbox(
        "Aircraft Type for Live Summary",
        aircraft_options,
        key="live_market_aircraft_type",
    )
    if st.button("Refresh Live Market Summary"):
        selected_family_rows = market_trends_df[
            market_trends_df["aircraft_family"]
            == identify_aircraft_family(selected_aircraft)
        ]
        market_trend = (
            {
                "demand_outlook": selected_family_rows.iloc[0]["demand_outlook"],
                "lease_rate_trend_pct": float(selected_family_rows.iloc[0]["lease_rate_trend_pct"]),
                "value_trend_pct": float(selected_family_rows.iloc[0]["value_trend_pct"]),
                "commentary": selected_family_rows.iloc[0]["commentary"],
            }
            if not selected_family_rows.empty
            else None
        )
        with st.spinner("Fetching live public market evidence and generating summary..."):
            st.session_state["live_market_summary_payload"] = run_live_market_summary(
                aircraft_type=selected_aircraft,
                market_trend=market_trend,
            )

    live_market_summary_payload = st.session_state.get("live_market_summary_payload")
    if live_market_summary_payload is not None:
        if live_market_summary_payload.get("success"):
            st.markdown(live_market_summary_payload["summary_text"])
        else:
            st.warning(live_market_summary_payload.get("error", "Live market summary was not available."))

        with st.expander("Live Summary Evidence", expanded=False):
            evidence = live_market_summary_payload.get("evidence", [])
            if not evidence:
                st.write("No evidence snippets were captured.")
            else:
                for item in evidence:
                    st.markdown(
                        f"- [{item['title']}]({item['url']})  \n"
                        f"  Query: `{item['query']}`  \n"
                        f"  Snippet: {item['snippet'] or 'No snippet returned.'}"
                    )


def main() -> None:
    """Run the Streamlit application."""
    st.set_page_config(page_title="Aircraft Asset Screening Tool V2", layout="wide")
    st.title("Aircraft Asset Screening Tool V2")
    st.caption(
        "Screening tool for indicative valuation, technical risk, lease scenario analysis, "
        "batch screening, and market trend review."
    )

    st.info(
        "This remains a screening-level tool. V2 adds batch analysis, engine-specific "
        "adjustments, family calibration, lease NPV, maintenance reserve proxy, and a "
        "market trend dashboard."
    )

    base_values_df = get_base_values()
    engine_adjustments_df = get_engine_adjustments()
    market_trends_df = get_market_trends()
    aircraft_types = sorted(base_values_df["aircraft_type"].unique().tolist())

    single_tab, batch_tab, dashboard_tab = st.tabs(
        ["Single Aircraft Analysis", "Batch CSV Analysis", "Market Trend Dashboard"]
    )

    with single_tab:
        st.subheader("Aircraft Inputs")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            aircraft_type = st.selectbox("Aircraft Type", aircraft_types, index=0)
            age_years = st.number_input("Age (Years)", min_value=0.0, value=10.0, step=0.5)
            flight_hours = st.number_input("Flight Hours", min_value=0, value=38000, step=500)
            flight_cycles = st.number_input("Flight Cycles", min_value=0, value=24000, step=500)
        with col2:
            status = st.selectbox("Status", ["Active", "Stored"], index=0)
            engine_type = st.text_input("Engine Type", value="CFM56-5B")
            llp_remaining_pct = st.slider("LLP Remaining (%)", min_value=0, max_value=100, value=60)
            next_shop_visit_years = st.number_input("Next Shop Visit (Years)", min_value=0.0, value=2.0, step=0.5)
        with col3:
            market_demand_score = st.slider("Market Demand Score", min_value=1, max_value=5, value=4)
            monthly_lease_rate_usd = st.number_input("Monthly Lease Rate (USD)", min_value=0, value=220000, step=10000)
            current_lease_status = st.selectbox("Current Lease Status", ["On Lease", "Off Lease"], index=0)
            operator_credit_score = st.slider("Operator Credit Score", min_value=1, max_value=5, value=4)
        with col4:
            suggested_lrf = default_lrf_by_type(aircraft_type)
            lrf_pct = st.number_input("LRF (%) as Decimal", min_value=0.0001, value=float(suggested_lrf), step=0.0001, format="%.4f")
            remaining_lease_years = st.number_input("Remaining Lease Years", min_value=0.0, value=5.0, step=0.5)
            discount_rate_pct = st.number_input("Discount Rate (%)", min_value=1.0, value=9.0, step=0.5)
            residual_value_pct_of_reference = st.slider("Residual Value (% of Reference)", min_value=10, max_value=90, value=55)

        run_analysis_clicked = st.button("Run V2 Analysis", type="primary")

        if run_analysis_clicked:
            try:
                st.session_state["analysis_payload"] = run_single_analysis(
                    aircraft_type=aircraft_type,
                    age_years=age_years,
                    flight_hours=int(flight_hours),
                    flight_cycles=int(flight_cycles),
                    status=status,
                    engine_type=engine_type,
                    llp_remaining_pct=float(llp_remaining_pct),
                    next_shop_visit_years=float(next_shop_visit_years),
                    market_demand_score=market_demand_score,
                    monthly_lease_rate_usd=float(monthly_lease_rate_usd),
                    lrf_pct=float(lrf_pct),
                    current_lease_status=current_lease_status,
                    operator_credit_score=operator_credit_score,
                    remaining_lease_years=float(remaining_lease_years),
                    discount_rate_pct=float(discount_rate_pct),
                    residual_value_pct_of_reference=float(residual_value_pct_of_reference),
                    base_values_df=base_values_df,
                    engine_adjustments_df=engine_adjustments_df,
                    market_trends_df=market_trends_df,
                )
                st.session_state.pop("web_review_payload", None)
                st.session_state.pop("ai_transaction_review_payload", None)
            except ValueError as exc:
                st.error(str(exc))
                return

        analysis_payload = st.session_state.get("analysis_payload")
        if analysis_payload is not None:
            render_single_results(analysis_payload)
            render_ai_transaction_review(analysis_payload)
            render_web_review(analysis_payload)

    with batch_tab:
        render_batch_tab(
            base_values_df=base_values_df,
            engine_adjustments_df=engine_adjustments_df,
            market_trends_df=market_trends_df,
        )

    with dashboard_tab:
        render_market_dashboard(
            market_trends_df=market_trends_df,
            engine_adjustments_df=engine_adjustments_df,
            base_values_df=base_values_df,
        )


if __name__ == "__main__":
    main()
