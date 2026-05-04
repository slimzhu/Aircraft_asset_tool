"""Utility helpers for the aircraft asset screening tool."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


def identify_aircraft_family(aircraft_type: str) -> str:
    """Return a simplified aircraft family identifier."""
    normalized = aircraft_type.strip().upper()

    if normalized.startswith(("A318", "A319", "A320", "A321")):
        return "narrowbody_a320_family"
    if normalized.startswith("B737"):
        return "narrowbody_b737_family"
    if normalized.startswith("B757"):
        return "narrowbody_b757_family"
    if normalized.startswith("A330"):
        return "widebody_a330_family"
    if normalized.startswith("A350"):
        return "widebody_a350_family"
    if normalized.startswith("B767"):
        return "widebody_b767_family"
    if normalized.startswith("B777"):
        return "widebody_b777_family"
    if normalized.startswith("B787"):
        return "widebody_b787_family"
    if normalized.startswith("B747"):
        return "very_large_b747_family"
    if normalized.startswith("A380"):
        return "very_large_a380_family"
    if normalized.startswith(("E170", "E175", "E190", "E195")):
        return "regional_ejet_family"
    return "other"


def is_narrowbody(aircraft_type: str) -> bool:
    """Return True when the aircraft is treated as a narrowbody."""
    return identify_aircraft_family(aircraft_type) in {
        "narrowbody_a320_family",
        "narrowbody_b737_family",
        "narrowbody_b757_family",
        "regional_ejet_family",
    }


def get_age_band(age_years: float) -> str:
    """Map an aircraft age to the configured age band."""
    if age_years <= 5:
        return "0-5"
    if age_years <= 10:
        return "6-10"
    if age_years <= 15:
        return "11-15"
    if age_years <= 20:
        return "16-20"
    return "20+"


def format_usd_millions(value_m: float | None) -> str:
    """Format a USD million value for display."""
    if value_m is None:
        return "N/A"
    return f"USD {value_m:,.1f}M"


def format_pct(value: float) -> str:
    """Format a decimal percentage such as -0.05 to -5.0%."""
    return f"{value * 100:.1f}%"


def load_csv(csv_path: str | Path) -> pd.DataFrame:
    """Load a CSV file from disk."""
    return pd.read_csv(csv_path)


def normalize_text(value: str | None) -> str:
    """Normalize user-facing text for comparisons."""
    if value is None:
        return ""
    return str(value).strip().upper()


def format_usd(value: float | None) -> str:
    """Format a raw USD value for display."""
    if value is None:
        return "N/A"
    return f"USD {value:,.0f}"
