"""
Report Generation Utilities for AgriInsight.

Builds downloadable CSV, multi-sheet Excel (.xlsx), and Markdown (.md)
analytical reports dynamically from the active dataset and session results.
No hardcoded conclusions or scores are ever emitted.
"""

from datetime import datetime
from io import BytesIO
from typing import Any
import pandas as pd

from utils.analysis import (
    compute_correlation_matrix,
    compute_descriptive_statistics,
    summarize_by_crop,
    summarize_by_location,
)
from utils.data_loader import get_location_column


def generate_excel_report(
    df: pd.DataFrame,
    dataset_name: str,
    dataset_citation: str,
    ml_results: dict[str, Any] | None = None,
) -> bytes:
    """
    Build a multi-sheet Excel workbook containing dataset metadata,
    descriptive statistics, correlation matrix, summaries, and ML results.

    Args:
        df: Active cleaned DataFrame.
        dataset_name: Active filename or label.
        dataset_citation: Source provenance string.
        ml_results: Optional trained ML results dictionary from session_state.

    Returns:
        Raw bytes of the generated .xlsx file ready for st.download_button.
    """
    output = BytesIO()
    location_col = get_location_column(df)
    numeric_cols = df.select_dtypes(include="number").columns.tolist()

    overview_df = pd.DataFrame(
        [
            {"Property": "Platform", "Value": "AgriInsight Agricultural Data Analytics"},
            {"Property": "Generated Timestamp", "Value": datetime.now().strftime("%Y-%m-%d %H:%M:%S")},
            {"Property": "Dataset Name", "Value": str(dataset_name)},
            {"Property": "Data Source Attribution", "Value": str(dataset_citation)},
            {"Property": "Total Rows", "Value": len(df)},
            {"Property": "Total Columns", "Value": len(df.columns)},
            {"Property": "Missing Cells Remaining", "Value": int(df.isna().sum().sum())},
        ]
    )

    desc_df = compute_descriptive_statistics(df)
    corr_df = compute_correlation_matrix(df, numeric_cols, method="pearson")
    crop_df = summarize_by_crop(df)
    region_df = summarize_by_location(df, location_col) if location_col else pd.DataFrame()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        overview_df.to_excel(writer, sheet_name="Overview", index=False)
        if not desc_df.empty:
            desc_df.to_excel(writer, sheet_name="Descriptive_Stats", index=False)
        if not corr_df.empty:
            corr_df.to_excel(writer, sheet_name="Pearson_Correlation", index=True)
        if not crop_df.empty:
            crop_df.to_excel(writer, sheet_name="Crop_Summary", index=False)
        if not region_df.empty:
            region_df.to_excel(writer, sheet_name="Regional_Summary", index=False)
        if ml_results and ml_results.get("valid"):
            ml_results["metrics_df"].to_excel(
                writer, sheet_name="ML_Model_Comparison", index=False
            )
        df.head(1000).to_excel(writer, sheet_name="Data_Sample_Max1000", index=False)

    return output.getvalue()


def dataframe_to_markdown(df: pd.DataFrame) -> str:
    """
    Convert a pandas DataFrame into a GitHub-flavored Markdown table
    without requiring external optional dependencies such as tabulate.

    Args:
        df: DataFrame to format.

    Returns:
        Markdown table string.
    """
    if df.empty:
        return "_No data available._"

    headers = [str(col) for col in df.columns]
    header_line = "| " + " | ".join(headers) + " |"
    separator_line = "| " + " | ".join(["---"] * len(headers)) + " |"

    row_lines = []
    for _, row in df.iterrows():
        values = [str(row[col]) for col in df.columns]
        row_lines.append("| " + " | ".join(values) + " |")

    return "\n".join([header_line, separator_line] + row_lines)


def generate_markdown_report(
    df: pd.DataFrame,
    dataset_name: str,
    dataset_citation: str,
    cleaning_history: list[str],
    ml_results: dict[str, Any] | None = None,
) -> str:
    """
    Generate a readable Markdown analytical summary calculated strictly from
    the active dataset and actual ML evaluations (if executed).

    Args:
        df: Active DataFrame.
        dataset_name: Active dataset label.
        dataset_citation: Provenance string.
        cleaning_history: List of cleaning actions applied by the user.
        ml_results: Optional ML results dictionary from session_state.

    Returns:
        Formatted Markdown report string.
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        "# AgriInsight Analytical Summary Report",
        "",
        f"- **Generated:** {timestamp}",
        f"- **Dataset:** {dataset_name}",
        f"- **Source Attribution:** {dataset_citation}",
        f"- **Observations:** {len(df):,} rows across {len(df.columns)} columns",
        f"- **Remaining Missing Cells:** {int(df.isna().sum().sum()):,}",
        "",
        "## 1. Data Cleaning Log",
    ]

    if cleaning_history:
        for idx, step in enumerate(cleaning_history, start=1):
            lines.append(f"{idx}. {step}")
    else:
        lines.append("No manual cleaning transformations were applied in this session.")

    lines.append("")
    lines.append("## 2. Descriptive Statistics")
    desc_df = compute_descriptive_statistics(df)
    if not desc_df.empty:
        lines.append(dataframe_to_markdown(desc_df))
    else:
        lines.append("No numeric columns available for descriptive statistics.")

    lines.append("")
    lines.append("## 3. Crop-Wise Summary")
    crop_df = summarize_by_crop(df)
    if not crop_df.empty:
        lines.append(dataframe_to_markdown(crop_df))
    else:
        lines.append("Crop column not present in the active dataset.")

    lines.append("")
    lines.append("## 4. Machine Learning Evaluation (Held-Out Test Split)")
    if ml_results and ml_results.get("valid"):
        lines.append(
            f"- **Target Variable:** `{ml_results['target_column']}`\n"
            f"- **Train Rows:** {ml_results['train_count']} | "
            f"**Test Rows:** {ml_results['test_count']}"
        )
        lines.append("")
        lines.append(dataframe_to_markdown(ml_results["metrics_df"]))
        lines.append("")
        lines.append(
            "_Note: Model metrics reflect performance on the held-out test set only. "
            "Predictions are statistical estimates and not guaranteed agricultural outcomes._"
        )
    else:
        lines.append(
            "No machine learning evaluation has been executed in the current session."
        )

    lines.extend(
        [
            "",
            "## 5. Methodological Caveat",
            "Observed correlations and regression fits describe statistical associations "
            "within the selected dataset and do not prove causation.",
        ]
    )
    return "\n".join(lines)
