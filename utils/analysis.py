"""
Statistical and Agricultural Data Analysis Utilities for AgriInsight.

Implements descriptive statistics, Pearson and Spearman correlations,
correlation matrices, Ordinary Least Squares (OLS) linear regression,
and grouped agricultural aggregations using pandas, numpy, scipy, and statsmodels.
"""

from typing import Any
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.api as sm


def compute_descriptive_statistics(
    df: pd.DataFrame,
    columns: list[str] | None = None,
) -> pd.DataFrame:
    """
    Calculate descriptive statistics for numeric columns in a DataFrame.

    Args:
        df: Input DataFrame.
        columns: Optional list of numeric columns to summarize.

    Returns:
        DataFrame with Count, Mean, Median, Std_Dev, Variance, Min, Q1, Q3, Max.
    """
    if columns is None:
        numeric_cols = df.select_dtypes(include="number").columns.tolist()
    else:
        numeric_cols = [
            c for c in columns if c in df.columns and pd.api.types.is_numeric_dtype(df[c])
        ]

    records = []
    for col in numeric_cols:
        series = df[col].dropna()
        if series.empty:
            continue
        records.append(
            {
                "Metric": col,
                "Count": int(series.count()),
                "Mean": round(float(series.mean()), 4),
                "Median": round(float(series.median()), 4),
                "Std_Dev": round(float(series.std(ddof=1)), 4) if len(series) > 1 else 0.0,
                "Min": round(float(series.min()), 4),
                "Q1 (25%)": round(float(series.quantile(0.25)), 4),
                "Q3 (75%)": round(float(series.quantile(0.75)), 4),
                "Max": round(float(series.max()), 4),
            }
        )

    return pd.DataFrame(records)


def compute_correlation_matrix(
    df: pd.DataFrame,
    columns: list[str],
    method: str = "pearson",
) -> pd.DataFrame:
    """
    Compute a Pearson or Spearman correlation matrix across selected numeric columns.

    Args:
        df: Input DataFrame.
        columns: List of numeric column names.
        method: Either "pearson" or "spearman".

    Returns:
        Square DataFrame of pairwise correlation coefficients.
    """
    valid_cols = [
        c for c in columns if c in df.columns and pd.api.types.is_numeric_dtype(df[c])
    ]
    if len(valid_cols) < 2:
        return pd.DataFrame()
    return df[valid_cols].corr(method=method).round(4)


def interpret_correlation_strength(r_value: float) -> str:
    """
    Convert a correlation coefficient into an objective strength label.

    Args:
        r_value: Correlation coefficient between -1 and 1.

    Returns:
        Plain-language strength and direction description.
    """
    abs_r = abs(r_value)
    direction = "positive" if r_value >= 0 else "negative"

    if abs_r < 0.10:
        return "negligible linear association"
    if abs_r < 0.30:
        return f"weak {direction} association"
    if abs_r < 0.50:
        return f"moderate {direction} association"
    if abs_r < 0.70:
        return f"moderately strong {direction} association"
    return f"strong {direction} association"


def compute_pairwise_correlation(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
) -> dict[str, Any]:
    """
    Compute Pearson r, Spearman rho, and two-sided p-values for two columns.

    Args:
        df: Input DataFrame.
        x_col: Independent / first numeric variable.
        y_col: Dependent / second numeric variable.

    Returns:
        Dictionary with sample size, coefficients, p-values, and interpretation.
    """
    if x_col not in df.columns or y_col not in df.columns:
        return {"valid": False, "message": "Selected column(s) not found in dataset."}

    pair_df = df[[x_col, y_col]].apply(pd.to_numeric, errors="coerce").dropna()
    n_obs = len(pair_df)

    if n_obs < 5:
        return {
            "valid": False,
            "n": n_obs,
            "message": (
                f"Only {n_obs} paired observation(s) available. At least 5 paired "
                "observations are required for reliable correlation testing."
            ),
        }

    x_vals = pair_df[x_col].to_numpy(dtype=float)
    y_vals = pair_df[y_col].to_numpy(dtype=float)

    if np.std(x_vals) == 0 or np.std(y_vals) == 0:
        return {
            "valid": False,
            "n": n_obs,
            "message": (
                "One of the selected variables has zero variance (all values identical), "
                "so correlation is undefined."
            ),
        }

    pearson_r, pearson_p = stats.pearsonr(x_vals, y_vals)
    spearman_rho, spearman_p = stats.spearmanr(x_vals, y_vals)

    return {
        "valid": True,
        "n": int(n_obs),
        "pearson_r": round(float(pearson_r), 4),
        "pearson_p": float(pearson_p),
        "spearman_rho": round(float(spearman_rho), 4),
        "spearman_p": float(spearman_p),
        "pearson_interpretation": interpret_correlation_strength(float(pearson_r)),
        "spearman_interpretation": interpret_correlation_strength(float(spearman_rho)),
    }


def fit_ols_regression(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
) -> dict[str, Any]:
    """
    Fit a simple Ordinary Least Squares (OLS) linear regression model: y = b0 + b1 * x.

    Args:
        df: Input DataFrame.
        x_col: Predictor column name.
        y_col: Target column name.

    Returns:
        Dictionary containing slope, intercept, R-squared, adjusted R-squared,
        p-value, RMSE of fit, and fitted values DataFrame.
    """
    if x_col not in df.columns or y_col not in df.columns:
        return {"valid": False, "message": "Selected column(s) missing from dataset."}

    reg_df = df[[x_col, y_col]].apply(pd.to_numeric, errors="coerce").dropna()
    n_obs = len(reg_df)

    if n_obs < 6:
        return {
            "valid": False,
            "n": n_obs,
            "message": (
                f"Only {n_obs} observation(s) available. At least 6 observations are "
                "needed for OLS regression estimation."
            ),
        }

    if reg_df[x_col].std() == 0:
        return {
            "valid": False,
            "n": n_obs,
            "message": f"Predictor '{x_col}' has zero variance; cannot fit a regression line.",
        }

    x_with_const = sm.add_constant(reg_df[x_col].to_numpy(dtype=float))
    y_vals = reg_df[y_col].to_numpy(dtype=float)

    ols_model = sm.OLS(y_vals, x_with_const).fit()

    intercept = float(ols_model.params[0])
    slope = float(ols_model.params[1])
    p_value_slope = float(ols_model.pvalues[1])
    r_squared = float(ols_model.rsquared)
    adj_r_squared = float(ols_model.rsquared_adj)
    residuals = ols_model.resid
    rmse_fit = float(np.sqrt(np.mean(residuals**2)))

    result_df = reg_df.copy()
    result_df["Fitted"] = ols_model.fittedvalues
    result_df["Residual"] = residuals

    return {
        "valid": True,
        "n": int(n_obs),
        "intercept": round(intercept, 4),
        "slope": round(slope, 6),
        "p_value": p_value_slope,
        "r_squared": round(r_squared, 4),
        "adj_r_squared": round(adj_r_squared, 4),
        "rmse_fit": round(rmse_fit, 4),
        "fitted_df": result_df,
    }


def summarize_by_crop(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregate observations by Crop to compute count, average yield,
    median yield, and total/mean production.

    Args:
        df: Active agricultural DataFrame.

    Returns:
        Summary DataFrame sorted by Mean Yield descending.
    """
    if "Crop" not in df.columns:
        return pd.DataFrame()

    agg_spec = {}
    if "Yield_Tonnes_per_Ha" in df.columns:
        agg_spec["Mean_Yield_t_ha"] = ("Yield_Tonnes_per_Ha", "mean")
        agg_spec["Median_Yield_t_ha"] = ("Yield_Tonnes_per_Ha", "median")
        agg_spec["Std_Yield_t_ha"] = ("Yield_Tonnes_per_Ha", "std")
    if "Production_Tonnes" in df.columns:
        agg_spec["Total_Production_t"] = ("Production_Tonnes", "sum")
        agg_spec["Mean_Production_t"] = ("Production_Tonnes", "mean")
    if "Area_Hectares" in df.columns:
        agg_spec["Total_Area_ha"] = ("Area_Hectares", "sum")

    if not agg_spec:
        return pd.DataFrame()

    grouped = df.groupby("Crop", as_index=False).agg(
        Observations=("Crop", "count"),
        **agg_spec,
    )
    for col in grouped.select_dtypes(include="number").columns:
        if col != "Observations":
            grouped[col] = grouped[col].round(3)

    if "Mean_Yield_t_ha" in grouped.columns:
        grouped = grouped.sort_values("Mean_Yield_t_ha", ascending=False)
    return grouped.reset_index(drop=True)


def summarize_by_location(df: pd.DataFrame, location_col: str) -> pd.DataFrame:
    """
    Aggregate agricultural and weather variables by country, state, or region.

    Args:
        df: Active DataFrame.
        location_col: Column name to group by (e.g., 'Country', 'Region', 'State').

    Returns:
        Aggregated DataFrame by location.
    """
    if location_col not in df.columns:
        return pd.DataFrame()

    agg_spec = {}
    if "Yield_Tonnes_per_Ha" in df.columns:
        agg_spec["Mean_Yield_t_ha"] = ("Yield_Tonnes_per_Ha", "mean")
    if "Production_Tonnes" in df.columns:
        agg_spec["Total_Production_t"] = ("Production_Tonnes", "sum")
    if "Annual_Rainfall_mm" in df.columns:
        agg_spec["Mean_Rainfall_mm"] = ("Annual_Rainfall_mm", "mean")
    if "Mean_Temperature_C" in df.columns:
        agg_spec["Mean_Temperature_C"] = ("Mean_Temperature_C", "mean")
    if "Relative_Humidity_pct" in df.columns:
        agg_spec["Mean_Humidity_pct"] = ("Relative_Humidity_pct", "mean")

    if not agg_spec:
        return pd.DataFrame()

    grouped = df.groupby(location_col, as_index=False).agg(
        Observations=(location_col, "count"),
        **agg_spec,
    )
    for col in grouped.select_dtypes(include="number").columns:
        if col != "Observations":
            grouped[col] = grouped[col].round(3)

    if "Mean_Yield_t_ha" in grouped.columns:
        grouped = grouped.sort_values("Mean_Yield_t_ha", ascending=False)
    return grouped.reset_index(drop=True)


def summarize_by_year(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregate annual agricultural and weather trends by Year.

    Args:
        df: Active DataFrame containing a 'Year' column.

    Returns:
        DataFrame sorted chronologically by Year.
    """
    if "Year" not in df.columns:
        return pd.DataFrame()

    agg_spec = {}
    if "Yield_Tonnes_per_Ha" in df.columns:
        agg_spec["Mean_Yield_t_ha"] = ("Yield_Tonnes_per_Ha", "mean")
    if "Production_Tonnes" in df.columns:
        agg_spec["Total_Production_t"] = ("Production_Tonnes", "sum")
    if "Annual_Rainfall_mm" in df.columns:
        agg_spec["Mean_Rainfall_mm"] = ("Annual_Rainfall_mm", "mean")
    if "Mean_Temperature_C" in df.columns:
        agg_spec["Mean_Temperature_C"] = ("Mean_Temperature_C", "mean")
    if "Relative_Humidity_pct" in df.columns:
        agg_spec["Mean_Humidity_pct"] = ("Relative_Humidity_pct", "mean")

    if not agg_spec:
        return pd.DataFrame()

    grouped = df.groupby("Year", as_index=False).agg(
        Observations=("Year", "count"),
        **agg_spec,
    )
    for col in grouped.select_dtypes(include="number").columns:
        if col not in ("Year", "Observations"):
            grouped[col] = grouped[col].round(3)

    return grouped.sort_values("Year").reset_index(drop=True)
