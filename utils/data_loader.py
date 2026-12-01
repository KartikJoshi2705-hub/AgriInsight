"""
Data Loading, Validation, and Session State Management for AgriInsight.

This module provides beginner-friendly functions to:
1. Load the verified built-in sample datasets (FAOSTAT + NASA POWER).
2. Load user-uploaded CSV or Excel (.xlsx/.xls) files.
3. Standardize common agricultural and weather column names without modifying values.
4. Validate dataset quality and track clear metadata in Streamlit session state.
"""

from pathlib import Path
from typing import Any
import pandas as pd
import streamlit as st


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
SAMPLE_MAIN_PATH = DATA_DIR / "authentic_crop_weather_sample.csv"
SAMPLE_MONTHLY_WEATHER_PATH = DATA_DIR / "nasa_power_monthly_weather.csv"

# Canonical column names expected across AgriInsight analytical pages
CANONICAL_COLUMNS = {
    "Year": ["year", "crop_year", "yr"],
    "Country": ["country", "entity", "nation", "area_name"],
    "Region": ["region", "state", "state_name", "macro_region", "zone", "province"],
    "District": ["district", "district_name", "county"],
    "Crop": ["crop", "crop_name", "commodity", "item"],
    "Season": ["season", "crop_season", "growing_season"],
    "Area_Hectares": ["area_hectares", "area", "area_ha", "harvested_area"],
    "Production_Tonnes": ["production_tonnes", "production", "prod_tonnes", "output"],
    "Yield_Tonnes_per_Ha": [
        "yield_tonnes_per_ha",
        "yield",
        "crop_yield",
        "yield_t_ha",
        "hg_ha_yield",
    ],
    "Annual_Rainfall_mm": [
        "annual_rainfall_mm",
        "rainfall_mm",
        "rainfall",
        "precipitation",
        "precip_mm",
        "annual_rainfall",
    ],
    "Mean_Temperature_C": [
        "mean_temperature_c",
        "temperature_c",
        "temperature",
        "avg_temp",
        "temp_c",
        "t2m",
    ],
    "Relative_Humidity_pct": [
        "relative_humidity_pct",
        "humidity_pct",
        "humidity",
        "rh2m",
        "relative_humidity",
    ],
}


def load_csv_or_excel(uploaded_file: Any) -> pd.DataFrame:
    """
    Read a Streamlit uploaded CSV or Excel file into a pandas DataFrame.

    Args:
        uploaded_file: File-like object returned by st.file_uploader.

    Returns:
        Raw pandas DataFrame loaded from the uploaded file.

    Raises:
        ValueError: If the file extension is unsupported or the file is empty.
    """
    filename = uploaded_file.name.lower()
    if filename.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    elif filename.endswith((".xlsx", ".xls")):
        df = pd.read_excel(uploaded_file, engine="openpyxl")
    else:
        raise ValueError(
            "Unsupported file format. Please upload a .csv, .xlsx, or .xls file."
        )

    if df.empty:
        raise ValueError("The uploaded file contains zero rows of data.")

    return df


def load_authentic_sample_dataset() -> pd.DataFrame | None:
    """
    Load the built-in verified FAOSTAT + NASA POWER sample dataset.

    Returns:
        DataFrame if the verified sample CSV exists, otherwise None.
    """
    if not SAMPLE_MAIN_PATH.exists():
        return None
    return pd.read_csv(SAMPLE_MAIN_PATH)


def load_monthly_weather_dataset() -> pd.DataFrame | None:
    """
    Load the verified NASA POWER monthly weather dataset for seasonal analysis.

    Returns:
        DataFrame if nasa_power_monthly_weather.csv exists, otherwise None.
    """
    if not SAMPLE_MONTHLY_WEATHER_PATH.exists():
        return None
    return pd.read_csv(SAMPLE_MONTHLY_WEATHER_PATH)


def auto_standardize_columns(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, str]]:
    """
    Standardize recognizable agricultural and weather column names to
    AgriInsight's canonical names without altering any underlying data values.

    Args:
        df: Input DataFrame with original column names.

    Returns:
        Tuple containing:
        - DataFrame with standardized column names where matched.
        - Dictionary mapping original column name -> canonical column name.
    """
    renamed_df = df.copy()
    applied_mapping = {}

    # Clean leading/trailing whitespace in column headers first
    cleaned_headers = {}
    for col in renamed_df.columns:
        cleaned_headers[col] = str(col).strip()
    renamed_df = renamed_df.rename(columns=cleaned_headers)

    existing_columns = list(renamed_df.columns)
    lower_to_original = {}
    for col in existing_columns:
        normalized = col.lower().replace(" ", "_").replace("-", "_")
        lower_to_original[normalized] = col

    rename_dict = {}
    for canonical_name, aliases in CANONICAL_COLUMNS.items():
        if canonical_name in existing_columns:
            continue
        for alias in aliases:
            if alias in lower_to_original:
                orig_col = lower_to_original[alias]
                if orig_col not in rename_dict:
                    rename_dict[orig_col] = canonical_name
                    applied_mapping[orig_col] = canonical_name
                break

    if rename_dict:
        renamed_df = renamed_df.rename(columns=rename_dict)

    # Derive Yield if user uploaded Area and Production (both > 0) without a Yield column
    if (
        "Yield_Tonnes_per_Ha" not in renamed_df.columns
        and "Production_Tonnes" in renamed_df.columns
        and "Area_Hectares" in renamed_df.columns
    ):
        prod_num = pd.to_numeric(renamed_df["Production_Tonnes"], errors="coerce")
        area_num = pd.to_numeric(renamed_df["Area_Hectares"], errors="coerce")
        valid_mask = prod_num.notna() & area_num.notna() & (area_num > 0)
        if valid_mask.any():
            renamed_df["Yield_Tonnes_per_Ha"] = pd.NA
            renamed_df.loc[valid_mask, "Yield_Tonnes_per_Ha"] = (
                prod_num.loc[valid_mask] / area_num.loc[valid_mask]
            ).round(4)

    return renamed_df, applied_mapping


def validate_dataset(df: pd.DataFrame) -> dict[str, Any]:
    """
    Inspect a DataFrame and return structured validation diagnostics.

    Args:
        df: DataFrame to inspect.

    Returns:
        Dictionary with row/column counts, missing totals, duplicate count,
        detected agricultural/weather columns, and warning messages.
    """
    if df is None or df.empty:
        return {
            "is_valid": False,
            "row_count": 0,
            "column_count": 0,
            "missing_cells": 0,
            "duplicate_rows": 0,
            "numeric_columns": [],
            "categorical_columns": [],
            "has_yield": False,
            "has_weather": False,
            "warnings": ["No dataset is currently loaded."],
        }

    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    categorical_cols = df.select_dtypes(exclude="number").columns.tolist()
    missing_cells = int(df.isna().sum().sum())
    duplicate_rows = int(df.duplicated().sum())

    weather_candidates = [
        "Annual_Rainfall_mm",
        "Mean_Temperature_C",
        "Relative_Humidity_pct",
        "Jun_Sep_Rainfall_mm",
        "Oct_Mar_Rainfall_mm",
        "Max_Temperature_C",
        "Min_Temperature_C",
    ]
    available_weather = [c for c in weather_candidates if c in df.columns]
    has_yield = "Yield_Tonnes_per_Ha" in df.columns
    has_production = "Production_Tonnes" in df.columns

    warnings = []
    if len(df) < 10:
        warnings.append(
            "Dataset has fewer than 10 rows. Statistical tests and machine learning "
            "splits will not be reliable."
        )
    if not has_yield and not has_production:
        warnings.append(
            "Neither 'Yield_Tonnes_per_Ha' nor 'Production_Tonnes' was detected. "
            "Use the column mapper on Data Exploration to assign your target column."
        )
    if not available_weather:
        warnings.append(
            "No standard weather columns (Rainfall, Temperature, Humidity) were "
            "detected. Weather correlation and ML features may be limited."
        )
    if missing_cells > 0:
        warnings.append(
            f"Detected {missing_cells} missing cell(s). Review and handle them "
            "explicitly on the Data Cleaning page."
        )
    if duplicate_rows > 0:
        warnings.append(
            f"Detected {duplicate_rows} exact duplicate row(s). Consider removing "
            "them on the Data Cleaning page."
        )

    return {
        "is_valid": len(df) > 0,
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "missing_cells": missing_cells,
        "duplicate_rows": duplicate_rows,
        "numeric_columns": numeric_cols,
        "categorical_columns": categorical_cols,
        "has_yield": has_yield,
        "has_production": has_production,
        "available_weather": available_weather,
        "warnings": warnings,
    }


def get_location_column(df: pd.DataFrame) -> str | None:
    """
    Identify the best available geographic grouping column in the dataset.

    Args:
        df: Active DataFrame.

    Returns:
        Name of the primary geographic column ('Country', 'Region', 'State', etc.)
        or None if no standard geographic column exists.
    """
    for candidate in ["Country", "Region", "State", "District", "Agro_Zone"]:
        if candidate in df.columns:
            return candidate
    return None


def initialize_session_state() -> None:
    """
    Ensure required dataset and metadata keys exist in Streamlit session_state.
    Loads the verified built-in sample dataset automatically on first launch
    if available on disk, clearly marked as Sample Data.
    """
    if "dataset_initialized" not in st.session_state:
        st.session_state["dataset_initialized"] = True
        sample_df = load_authentic_sample_dataset()
        if sample_df is not None:
            st.session_state["raw_df"] = sample_df.copy()
            st.session_state["clean_df"] = sample_df.copy()
            st.session_state["dataset_source_type"] = "Authentic Sample Data"
            st.session_state["dataset_name"] = "authentic_crop_weather_sample.csv"
            st.session_state["dataset_citation"] = (
                "FAOSTAT (2025) via Our World in Data & NASA POWER Agroclimatology v2 "
                "(2000-2023, 15 countries, 7 crops)."
            )
            st.session_state["is_sample_data"] = True
        else:
            st.session_state["raw_df"] = None
            st.session_state["clean_df"] = None
            st.session_state["dataset_source_type"] = "No Dataset Loaded"
            st.session_state["dataset_name"] = None
            st.session_state["dataset_citation"] = None
            st.session_state["is_sample_data"] = False

        st.session_state["cleaning_history"] = []
        st.session_state["column_mapping_applied"] = {}
        st.session_state["ml_results"] = None


def set_uploaded_dataset(
    raw_df: pd.DataFrame,
    filename: str,
    citation: str = "User-uploaded dataset",
) -> dict[str, str]:
    """
    Store a newly uploaded dataset in session_state after column standardization.

    Args:
        raw_df: Raw DataFrame read from CSV or Excel.
        filename: Original uploaded filename.
        citation: User-provided source description.

    Returns:
        Dictionary of automatic column renamings applied.
    """
    standardized_df, mapping = auto_standardize_columns(raw_df)
    st.session_state["raw_df"] = standardized_df.copy()
    st.session_state["clean_df"] = standardized_df.copy()
    st.session_state["dataset_source_type"] = "User Uploaded Dataset"
    st.session_state["dataset_name"] = filename
    st.session_state["dataset_citation"] = citation
    st.session_state["is_sample_data"] = False
    st.session_state["cleaning_history"] = []
    st.session_state["column_mapping_applied"] = mapping
    st.session_state["ml_results"] = None
    return mapping


def reset_to_sample_dataset() -> bool:
    """
    Clear any user-uploaded dataset from session_state and reload the verified
    built-in sample dataset if present.

    Returns:
        True if the sample dataset was restored, False if unavailable.
    """
    sample_df = load_authentic_sample_dataset()
    st.session_state["cleaning_history"] = []
    st.session_state["column_mapping_applied"] = {}
    st.session_state["ml_results"] = None

    if sample_df is not None:
        st.session_state["raw_df"] = sample_df.copy()
        st.session_state["clean_df"] = sample_df.copy()
        st.session_state["dataset_source_type"] = "Authentic Sample Data"
        st.session_state["dataset_name"] = "authentic_crop_weather_sample.csv"
        st.session_state["dataset_citation"] = (
            "FAOSTAT (2025) via Our World in Data & NASA POWER Agroclimatology v2 "
            "(2000-2023, 15 countries, 7 crops)."
        )
        st.session_state["is_sample_data"] = True
        return True

    st.session_state["raw_df"] = None
    st.session_state["clean_df"] = None
    st.session_state["dataset_source_type"] = "No Dataset Loaded"
    st.session_state["dataset_name"] = None
    st.session_state["dataset_citation"] = None
    st.session_state["is_sample_data"] = False
    return False


def clear_all_session_data() -> None:
    """
    Delete the currently loaded raw/cleaned dataset and ML results from
    Streamlit session_state (used for user privacy control).
    """
    st.session_state["raw_df"] = None
    st.session_state["clean_df"] = None
    st.session_state["dataset_source_type"] = "No Dataset Loaded"
    st.session_state["dataset_name"] = None
    st.session_state["dataset_citation"] = None
    st.session_state["is_sample_data"] = False
    st.session_state["cleaning_history"] = []
    st.session_state["column_mapping_applied"] = {}
    st.session_state["ml_results"] = None


def get_active_dataframe() -> pd.DataFrame | None:
    """
    Retrieve the current working DataFrame (cleaned if modified, otherwise raw).

    Returns:
        Active pandas DataFrame or None if no dataset is loaded.
    """
    initialize_session_state()
    clean_df = st.session_state.get("clean_df")
    if clean_df is not None:
        return clean_df
    return st.session_state.get("raw_df")
