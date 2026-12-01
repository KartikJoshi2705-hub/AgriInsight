"""
Page 6: Correlation Analysis.

Computes Pearson and Spearman correlation matrices, annotated heatmaps,
and pairwise statistical tests with p-values and scatter visualizations.
Explicitly reminds users that correlation does not establish causation.
"""

import streamlit as st

from utils.analysis import (
    compute_correlation_matrix,
    compute_pairwise_correlation,
    fit_ols_regression,
)
from utils.data_loader import (
    get_active_dataframe,
    get_location_column,
    initialize_session_state,
)
from utils.visualization import (
    apply_professional_theme,
    plot_correlation_heatmap,
    plot_scatter_with_ols,
    render_page_header,
    render_sidebar_dataset_status,
)


st.set_page_config(page_title="Correlation Analysis | AgriInsight", layout="wide")
apply_professional_theme()
initialize_session_state()
render_sidebar_dataset_status()

render_page_header(
    title="Weather & Yield Correlation Analysis",
    description=(
        "Measure linear (Pearson) and monotonic rank (Spearman) associations "
        "between meteorological variables and crop production metrics."
    ),
    source_label=st.session_state.get("dataset_source_type"),
)

df = get_active_dataframe()
if df is None or df.empty:
    st.warning("No dataset is loaded. Open **Data Exploration** first.")
    st.stop()

location_col = get_location_column(df)
filtered = df.copy()

# Subgroup filters (important to prevent Simpson's paradox across mixed crops)
f1, f2 = st.columns(2)
if "Crop" in filtered.columns:
    crops = ["All Crops Combined"] + sorted(filtered["Crop"].dropna().astype(str).unique().tolist())
    chosen_crop = f1.selectbox("Filter by Crop (Recommended for Valid Correlation)", options=crops)
    if chosen_crop != "All Crops Combined":
        filtered = filtered[filtered["Crop"].astype(str) == chosen_crop]

if location_col:
    locs = ["All Locations Combined"] + sorted(
        filtered[location_col].dropna().astype(str).unique().tolist()
    )
    chosen_loc = f2.selectbox(f"Filter by {location_col}", options=locs)
    if chosen_loc != "All Locations Combined":
        filtered = filtered[filtered[location_col].astype(str) == chosen_loc]

st.markdown(
    """
    <div class="agri-note-box">
        <strong>Scientific Reminder:</strong> Correlation measures the strength and direction
        of statistical association between two variables. A high correlation does
        <strong>not</strong> prove that changes in weather caused changes in crop yield.
        Filter by a specific crop and region to avoid misleading cross-crop aggregation effects.
    </div>
    """,
    unsafe_allow_html=True,
)

numeric_cols = filtered.select_dtypes(include="number").columns.tolist()
if len(numeric_cols) < 2:
    st.info("At least two numeric columns are required for correlation analysis.")
    st.stop()

if len(filtered) < 5:
    st.warning(
        f"Only {len(filtered)} observation(s) match the current filter. At least 5 "
        "observations are required for reliable correlation coefficients."
    )
    st.stop()

# 1. Correlation Matrix & Heatmap
st.markdown("### 1. Multi-Variable Correlation Matrix & Heatmap")
default_cols = [
    c
    for c in [
        "Yield_Tonnes_per_Ha",
        "Production_Tonnes",
        "Annual_Rainfall_mm",
        "Jun_Sep_Rainfall_mm",
        "Mean_Temperature_C",
        "Relative_Humidity_pct",
    ]
    if c in numeric_cols
]
if len(default_cols) < 2:
    default_cols = numeric_cols[:6]

m_col1, m_col2 = st.columns([2, 1])
selected_cols = m_col1.multiselect(
    "Select Numeric Variables for Matrix",
    options=numeric_cols,
    default=default_cols,
)
corr_method = m_col2.radio(
    "Correlation Method",
    options=["pearson", "spearman"],
    format_func=lambda x: "Pearson (Linear)" if x == "pearson" else "Spearman (Rank / Monotonic)",
)

if len(selected_cols) >= 2:
    corr_matrix = compute_correlation_matrix(filtered, selected_cols, method=corr_method)
    h_left, h_right = st.columns([3, 2])
    with h_left:
        st.plotly_chart(
            plot_correlation_heatmap(
                corr_matrix,
                title=f"{corr_method.capitalize()} Correlation Matrix Heatmap (n = {len(filtered)})",
            ),
            use_container_width=True,
        )
    with h_right:
        st.markdown("**Numeric Correlation Table**")
        st.dataframe(corr_matrix, use_container_width=True)
else:
    st.info("Select at least 2 numeric variables to build the correlation matrix.")

st.divider()

# 2. Pairwise Hypothesis Testing
st.markdown("### 2. Pairwise Correlation & Significance Inspection")
p1, p2 = st.columns(2)
x_default = (
    numeric_cols.index("Annual_Rainfall_mm")
    if "Annual_Rainfall_mm" in numeric_cols
    else 0
)
y_default = (
    numeric_cols.index("Yield_Tonnes_per_Ha")
    if "Yield_Tonnes_per_Ha" in numeric_cols
    else min(1, len(numeric_cols) - 1)
)
x_var = p1.selectbox("Variable X (Predictor / Weather)", options=numeric_cols, index=x_default)
y_var = p2.selectbox("Variable Y (Target / Production)", options=numeric_cols, index=y_default)

if x_var == y_var:
    st.info("Select two different variables to evaluate pairwise correlation.")
else:
    pair_res = compute_pairwise_correlation(filtered, x_var, y_var)
    ols_res = fit_ols_regression(filtered, x_var, y_var)

    if not pair_res.get("valid"):
        st.warning(pair_res.get("message"))
    else:
        r1, r2, r3, r4, r5 = st.columns(5)
        r1.metric("Paired Samples (n)", pair_res["n"])
        r2.metric("Pearson r", f"{pair_res['pearson_r']:.4f}")
        r3.metric("Pearson p-value", f"{pair_res['pearson_p']:.4g}")
        r4.metric("Spearman ρ", f"{pair_res['spearman_rho']:.4f}")
        r5.metric("Spearman p-value", f"{pair_res['spearman_p']:.4g}")

        st.write(
            f"- **Pearson Interpretation:** {pair_res['pearson_interpretation']}.\n"
            f"- **Spearman Interpretation:** {pair_res['spearman_interpretation']}."
        )
        if pair_res["pearson_p"] < 0.05:
            st.caption(
                "Note: p < 0.05 indicates statistical significance against the null hypothesis "
                "of zero linear correlation within this sample, not causal proof."
            )
        else:
            st.caption(
                "Note: p >= 0.05 indicates insufficient evidence to reject zero linear "
                "correlation in this filtered subgroup."
            )

        fig_pair = plot_scatter_with_ols(
            filtered,
            x_col=x_var,
            y_col=y_var,
            x_label=x_var,
            y_label=y_var,
            title=f"{x_var} vs. {y_var}",
            color_col="Crop" if "Crop" in filtered.columns else None,
            ols_line_df=ols_res.get("fitted_df") if ols_res.get("valid") else None,
        )
        st.plotly_chart(fig_pair, use_container_width=True)
