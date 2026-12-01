"""
Data Cleaning and Quality Auditing Utilities for AgriInsight.

Provides transparent, user-controlled methods to inspect missing values,
duplicate rows, data types, and statistical outliers (IQR method).
All transformations are explicitly selected by the user and recorded.
"""

from typing import Any
import pandas as pd


def get_missing_value_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Build a column-by-column summary of missing values and data types.

    Args:
        df: Input pandas DataFrame.

    Returns:
        DataFrame with Column, Data_Type, Non_Null_Count, Missing_Count,
        and Missing_Percentage.
    """
    total_rows = len(df)
    summary_rows = []

    for col in df.columns:
        missing_count = int(df[col].isna().sum())
        non_null_count = int(total_rows - missing_count)
        missing_pct = round((missing_count / total_rows) * 100, 2) if total_rows > 0 else 0.0
        summary_rows.append(
            {
                "Column": col,
                "Data_Type": str(df[col].dtype),
                "Non_Null_Count": non_null_count,
                "Missing_Count": missing_count,
                "Missing_Percentage": missing_pct,
            }
        )

    return pd.DataFrame(summary_rows)


def remove_duplicate_rows(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """
    Remove exact duplicate rows from the DataFrame.

    Args:
        df: Input DataFrame.

    Returns:
        Tuple of (deduplicated DataFrame, number of rows removed).
    """
    before_count = len(df)
    cleaned = df.drop_duplicates().reset_index(drop=True)
    removed = before_count - len(cleaned)
    return cleaned, removed


def apply_missing_value_strategy(
    df: pd.DataFrame,
    strategy: str,
    selected_columns: list[str] | None = None,
) -> tuple[pd.DataFrame, str]:
    """
    Handle missing values using an explicit user-selected strategy.

    Args:
        df: Input DataFrame.
        strategy: One of:
            - "Drop Rows with Missing Values"
            - "Fill Numeric Columns with Mean"
            - "Fill Numeric Columns with Median"
            - "Fill Categorical Columns with Mode"
        selected_columns: Optional subset of columns to process. Defaults to all.

    Returns:
        Tuple of (updated DataFrame, human-readable action summary).
    """
    cleaned = df.copy()
    columns_to_use = selected_columns if selected_columns else list(cleaned.columns)
    columns_to_use = [c for c in columns_to_use if c in cleaned.columns]

    if not columns_to_use:
        return cleaned, "No matching columns selected; no changes applied."

    if strategy == "Drop Rows with Missing Values":
        before_rows = len(cleaned)
        cleaned = cleaned.dropna(subset=columns_to_use).reset_index(drop=True)
        dropped = before_rows - len(cleaned)
        return cleaned, f"Dropped {dropped} row(s) with missing values in {len(columns_to_use)} column(s)."

    if strategy == "Fill Numeric Columns with Mean":
        filled_cols = []
        for col in columns_to_use:
            if pd.api.types.is_numeric_dtype(cleaned[col]) and cleaned[col].isna().any():
                mean_val = cleaned[col].mean()
                if pd.notna(mean_val):
                    cleaned[col] = cleaned[col].fillna(round(float(mean_val), 4))
                    filled_cols.append(f"{col} (mean={mean_val:.2f})")
        if not filled_cols:
            return cleaned, "No missing values found in selected numeric columns."
        return cleaned, "Filled numeric missing values with column mean: " + ", ".join(filled_cols)

    if strategy == "Fill Numeric Columns with Median":
        filled_cols = []
        for col in columns_to_use:
            if pd.api.types.is_numeric_dtype(cleaned[col]) and cleaned[col].isna().any():
                median_val = cleaned[col].median()
                if pd.notna(median_val):
                    cleaned[col] = cleaned[col].fillna(round(float(median_val), 4))
                    filled_cols.append(f"{col} (median={median_val:.2f})")
        if not filled_cols:
            return cleaned, "No missing values found in selected numeric columns."
        return cleaned, "Filled numeric missing values with column median: " + ", ".join(filled_cols)

    if strategy == "Fill Categorical Columns with Mode":
        filled_cols = []
        for col in columns_to_use:
            if not pd.api.types.is_numeric_dtype(cleaned[col]) and cleaned[col].isna().any():
                mode_series = cleaned[col].mode(dropna=True)
                if not mode_series.empty:
                    mode_val = mode_series.iloc[0]
                    cleaned[col] = cleaned[col].fillna(mode_val)
                    filled_cols.append(f"{col} (mode={mode_val})")
        if not filled_cols:
            return cleaned, "No missing values found in selected categorical columns."
        return cleaned, "Filled categorical missing values with mode: " + ", ".join(filled_cols)

    return cleaned, "Unknown cleaning strategy selected; no changes applied."


def detect_iqr_outliers(df: pd.DataFrame, column: str) -> dict[str, Any]:
    """
    Detect statistical outliers in a numeric column using the 1.5 * IQR rule.

    Args:
        df: Input DataFrame.
        column: Name of a numeric column.

    Returns:
        Dictionary containing Q1, Q3, IQR, lower_bound, upper_bound,
        outlier_count, outlier_percentage, and outlier_mask.
    """
    if column not in df.columns or not pd.api.types.is_numeric_dtype(df[column]):
        return {
            "valid": False,
            "message": f"Column '{column}' is not numeric.",
        }

    series = df[column].dropna()
    if len(series) < 4:
        return {
            "valid": False,
            "message": "At least 4 non-null observations are required to compute IQR.",
        }

    q1 = float(series.quantile(0.25))
    q3 = float(series.quantile(0.75))
    iqr = q3 - q1
    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr

    outlier_mask = (df[column] < lower_bound) | (df[column] > upper_bound)
    outlier_count = int(outlier_mask.sum())
    outlier_pct = round((outlier_count / len(series)) * 100, 2) if len(series) > 0 else 0.0

    return {
        "valid": True,
        "q1": round(q1, 4),
        "q3": round(q3, 4),
        "iqr": round(iqr, 4),
        "lower_bound": round(lower_bound, 4),
        "upper_bound": round(upper_bound, 4),
        "outlier_count": outlier_count,
        "outlier_percentage": outlier_pct,
        "outlier_mask": outlier_mask,
    }


def handle_outliers_iqr(
    df: pd.DataFrame,
    column: str,
    action: str,
) -> tuple[pd.DataFrame, str]:
    """
    Apply an explicit IQR outlier treatment to a numeric column.

    Args:
        df: Input DataFrame.
        column: Target numeric column.
        action: Either "Remove Outlier Rows" or "Cap Outliers at IQR Bounds".

    Returns:
        Tuple of (updated DataFrame, action description).
    """
    info = detect_iqr_outliers(df, column)
    if not info.get("valid"):
        return df.copy(), info.get("message", "Could not evaluate outliers.")

    if info["outlier_count"] == 0:
        return df.copy(), f"No IQR outliers detected in '{column}'."

    cleaned = df.copy()
    if action == "Remove Outlier Rows":
        mask = info["outlier_mask"].fillna(False)
        cleaned = cleaned.loc[~mask].reset_index(drop=True)
        return (
            cleaned,
            f"Removed {info['outlier_count']} IQR outlier row(s) from '{column}' "
            f"(outside [{info['lower_bound']}, {info['upper_bound']}]).",
        )

    if action == "Cap Outliers at IQR Bounds":
        cleaned[column] = cleaned[column].clip(
            lower=info["lower_bound"], upper=info["upper_bound"]
        )
        return (
            cleaned,
            f"Capped {info['outlier_count']} value(s) in '{column}' to "
            f"[{info['lower_bound']}, {info['upper_bound']}].",
        )

    return cleaned, "No outlier action taken."


def convert_column_type(
    df: pd.DataFrame,
    column: str,
    target_type: str,
) -> tuple[pd.DataFrame, str]:
    """
    Convert a column's data type safely with transparent error/coercion counts.

    Args:
        df: Input DataFrame.
        column: Column name to convert.
        target_type: One of "Numeric (float)", "Integer (nullable Int64)", or "Text (string)".

    Returns:
        Tuple of (updated DataFrame, conversion status message).
    """
    cleaned = df.copy()
    if column not in cleaned.columns:
        return cleaned, f"Column '{column}' does not exist."

    before_na = int(cleaned[column].isna().sum())

    if target_type == "Numeric (float)":
        cleaned[column] = pd.to_numeric(cleaned[column], errors="coerce")
        after_na = int(cleaned[column].isna().sum())
        new_na = after_na - before_na
        return (
            cleaned,
            f"Converted '{column}' to numeric float ({new_na} unparseable value(s) became NaN).",
        )

    if target_type == "Integer (nullable Int64)":
        numeric_vals = pd.to_numeric(cleaned[column], errors="coerce").round()
        cleaned[column] = numeric_vals.astype("Int64")
        after_na = int(cleaned[column].isna().sum())
        new_na = after_na - before_na
        return (
            cleaned,
            f"Converted '{column}' to nullable integer Int64 ({new_na} value(s) became NA).",
        )

    if target_type == "Text (string)":
        cleaned[column] = cleaned[column].astype("string")
        return cleaned, f"Converted '{column}' to text string."

    return cleaned, "Unsupported target type requested."


def compare_before_after(before_df: pd.DataFrame, after_df: pd.DataFrame) -> dict[str, Any]:
    """
    Compute structural metrics comparing raw and cleaned DataFrames.

    Args:
        before_df: Original raw DataFrame.
        after_df: Current cleaned DataFrame.

    Returns:
        Dictionary of before/after counts and deltas.
    """
    return {
        "rows_before": int(len(before_df)),
        "rows_after": int(len(after_df)),
        "rows_removed": int(len(before_df) - len(after_df)),
        "cols_before": int(len(before_df.columns)),
        "cols_after": int(len(after_df.columns)),
        "missing_before": int(before_df.isna().sum().sum()),
        "missing_after": int(after_df.isna().sum().sum()),
        "duplicates_before": int(before_df.duplicated().sum()),
        "duplicates_after": int(after_df.duplicated().sum()),
    }
