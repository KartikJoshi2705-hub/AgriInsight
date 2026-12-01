"""
Page 3: Data Cleaning.

Provides transparent, user-controlled missing-value inspection and handling,
duplicate removal, column type conversion, and IQR outlier inspection.
All changes are explicitly triggered by the user and logged.
"""

import streamlit as st

from utils.data_cleaning import (
    apply_missing_value_strategy,
    compare_before_after,
    convert_column_type,
    detect_iqr_outliers,
    get_missing_value_summary,
    handle_outliers_iqr,
    remove_duplicate_rows,
)
from utils.data_loader import get_active_dataframe, initialize_session_state
from utils.visualization import (
    apply_professional_theme,
    plot_bar_chart,
    plot_box_distribution,
    render_page_header,
    render_sidebar_dataset_status,
)


st.set_page_config(page_title="Data Cleaning | AgriInsight", layout="wide")
apply_professional_theme()
initialize_session_state()
render_sidebar_dataset_status()

render_page_header(
    title="Data Cleaning & Quality Management",
    description=(
        "Inspect missing observations, duplicate rows, data types, and statistical "
        "outliers. Every cleaning action is user-selected and logged transparently."
    ),
    source_label=st.session_state.get("dataset_source_type"),
)

raw_df = st.session_state.get("raw_df")
clean_df = get_active_dataframe()

if clean_df is None or raw_df is None or clean_df.empty:
    st.warning("No dataset is loaded. Open **Data Exploration** first.")
    st.stop()

# Before vs After Summary
comparison = compare_before_after(raw_df, clean_df)
m1, m2, m3, m4 = st.columns(4)
m1.metric(
    "Active Rows",
    f"{comparison['rows_after']:,}",
    delta=f"{-comparison['rows_removed']} removed" if comparison["rows_removed"] else None,
)
m2.metric("Active Columns", f"{comparison['cols_after']}")
m3.metric(
    "Missing Cells",
    f"{comparison['missing_after']:,}",
    delta=f"{comparison['missing_after'] - comparison['missing_before']}"
    if comparison["missing_after"] != comparison["missing_before"]
    else None,
)
m4.metric("Duplicate Rows", f"{comparison['duplicates_after']:,}")

st.divider()

# 1. Missing Value Audit & Strategy
st.markdown("### 1. Missing Value Audit and Treatment")
missing_df = get_missing_value_summary(clean_df)
col_audit_left, col_audit_right = st.columns([3, 2])

with col_audit_left:
    st.dataframe(missing_df, use_container_width=True, hide_index=True)

with col_audit_right:
    cols_with_na = missing_df[missing_df["Missing_Count"] > 0]
    if not cols_with_na.empty:
        fig_na = plot_bar_chart(
            cols_with_na,
            x_col="Column",
            y_col="Missing_Count",
            x_label="Column",
            y_label="Missing Cell Count",
            title="Missing Values by Column",
        )
        st.plotly_chart(fig_na, use_container_width=True)
    else:
        st.success("Zero missing cells detected in the active dataset.")

with st.expander("Apply Explicit Missing Value Strategy"):
    st.markdown(
        """
        **Statistical Guidance:**
        - **Drop Rows:** Preserves only genuine observed records, but reduces sample size.
        - **Mean / Median Imputation:** Retains sample count, but artificially reduces
          variance and weakens correlation accuracy when many values are missing.
        - **Mode Imputation:** Replaces missing text labels with the most frequent category.
        """
    )
    strategy_choice = st.selectbox(
        "Select Missing Value Strategy",
        options=[
            "Drop Rows with Missing Values",
            "Fill Numeric Columns with Mean",
            "Fill Numeric Columns with Median",
            "Fill Categorical Columns with Mode",
        ],
    )
    target_cols = st.multiselect(
        "Columns to Process (Leave empty to apply across all columns)",
        options=list(clean_df.columns),
    )
    if st.button("Apply Missing Value Treatment"):
        updated_df, msg = apply_missing_value_strategy(
            clean_df,
            strategy=strategy_choice,
            selected_columns=target_cols if target_cols else None,
        )
        st.session_state["clean_df"] = updated_df
        st.session_state["cleaning_history"].append(msg)
        st.session_state["ml_results"] = None
        st.success(msg)
        st.rerun()

st.divider()

# 2. Duplicates & Data Type Conversion
c_dup, c_type = st.columns(2)

with c_dup:
    st.markdown("### 2. Duplicate Row Check")
    dup_count = comparison["duplicates_after"]
    st.write(f"Exact duplicate rows currently in dataset: **{dup_count}**")
    if st.button("Remove Exact Duplicate Rows"):
        updated_df, removed = remove_duplicate_rows(clean_df)
        st.session_state["clean_df"] = updated_df
        msg = f"Removed {removed} exact duplicate row(s)."
        st.session_state["cleaning_history"].append(msg)
        st.session_state["ml_results"] = None
        st.success(msg)
        st.rerun()

with c_type:
    st.markdown("### 3. Column Type Conversion")
    conv_col = st.selectbox("Column to Convert", options=list(clean_df.columns))
    target_type = st.selectbox(
        "Target Data Type",
        options=["Numeric (float)", "Integer (nullable Int64)", "Text (string)"],
    )
    if st.button("Convert Column Type"):
        updated_df, msg = convert_column_type(clean_df, conv_col, target_type)
        st.session_state["clean_df"] = updated_df
        st.session_state["cleaning_history"].append(msg)
        st.session_state["ml_results"] = None
        st.success(msg)
        st.rerun()

st.divider()

# 4. IQR Outlier Inspection
st.markdown("### 4. Statistical Outlier Inspection (1.5 × IQR Rule)")
numeric_cols = clean_df.select_dtypes(include="number").columns.tolist()

if numeric_cols:
    out_c1, out_c2 = st.columns([2, 3])
    with out_c1:
        selected_num_col = st.selectbox(
            "Select Numeric Column to Inspect",
            options=numeric_cols,
            index=numeric_cols.index("Yield_Tonnes_per_Ha")
            if "Yield_Tonnes_per_Ha" in numeric_cols
            else 0,
        )
        outlier_info = detect_iqr_outliers(clean_df, selected_num_col)
        if outlier_info.get("valid"):
            st.write(
                f"- **Q1 (25%):** {outlier_info['q1']}\n"
                f"- **Q3 (75%):** {outlier_info['q3']}\n"
                f"- **IQR:** {outlier_info['iqr']}\n"
                f"- **Acceptable Range:** [{outlier_info['lower_bound']}, {outlier_info['upper_bound']}]\n"
                f"- **Detected Outliers:** {outlier_info['outlier_count']} "
                f"({outlier_info['outlier_percentage']}%)"
            )
            st.caption(
                "Note: Across mixed crops (e.g., Potatoes vs. Wheat), higher-yielding crops "
                "may appear as global IQR outliers even when values are biologically genuine."
            )
            outlier_action = st.radio(
                "Outlier Action",
                options=["Keep Outliers (Inspection Only)", "Cap Outliers at IQR Bounds", "Remove Outlier Rows"],
            )
            if outlier_action != "Keep Outliers (Inspection Only)":
                if st.button("Apply Outlier Action"):
                    updated_df, msg = handle_outliers_iqr(clean_df, selected_num_col, outlier_action)
                    st.session_state["clean_df"] = updated_df
                    st.session_state["cleaning_history"].append(msg)
                    st.session_state["ml_results"] = None
                    st.success(msg)
                    st.rerun()
        else:
            st.info(outlier_info.get("message", "Unable to evaluate outliers."))

    with out_c2:
        if "Crop" in clean_df.columns:
            fig_box = plot_box_distribution(
                clean_df,
                x_col="Crop",
                y_col=selected_num_col,
                x_label="Crop",
                y_label=selected_num_col,
                title=f"Distribution of {selected_num_col} by Crop",
            )
        else:
            clean_df_tmp = clean_df.copy()
            clean_df_tmp["All_Records"] = "Dataset"
            fig_box = plot_box_distribution(
                clean_df_tmp,
                x_col="All_Records",
                y_col=selected_num_col,
                x_label="Dataset",
                y_label=selected_num_col,
                title=f"Distribution of {selected_num_col}",
            )
        st.plotly_chart(fig_box, use_container_width=True)
else:
    st.info("No numeric columns found for outlier inspection.")

st.divider()

# 5. Cleaning Log, Reset, and Cleaned CSV Download
st.markdown("### 5. Cleaning History and Export")
history = st.session_state.get("cleaning_history", [])
if history:
    for idx, entry in enumerate(history, start=1):
        st.write(f"{idx}. {entry}")
else:
    st.write("No cleaning modifications applied yet; active dataset matches raw loaded data.")

b_col1, b_col2 = st.columns(2)
with b_col1:
    if st.button("Reset Cleaned Data to Raw Original"):
        st.session_state["clean_df"] = raw_df.copy()
        st.session_state["cleaning_history"] = []
        st.session_state["ml_results"] = None
        st.success("Reset active dataset to raw original state.")
        st.rerun()

with b_col2:
    csv_bytes = clean_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download Cleaned Dataset (CSV)",
        data=csv_bytes,
        file_name="agriinsight_cleaned_dataset.csv",
        mime="text/csv",
    )
