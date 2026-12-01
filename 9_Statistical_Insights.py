"""
Page 9: Statistical Insights.

Computes descriptive statistics, Ordinary Least Squares (OLS) regression
tables with Statsmodels, residual diagnostics, and objective, dynamically
calculated analytical summaries with explicit statistical caveats.
"""

import plotly.express as px
import streamlit as st

from utils.analysis import (
    compute_descriptive_statistics,
    compute_pairwise_correlation,
    fit_ols_regression,
)
from utils.data_loader import (
    get_active_dataframe,
    get_location_column,
    initialize_session_state,
)
from utils.visualization import (
    CHARCOAL_TEXT,
    FOREST_GREEN,
    GRID_LINE,
    PRIMARY_GREEN,
    apply_professional_theme,
    plot_scatter_with_ols,
    render_page_header,
    render_sidebar_dataset_status,
)


st.set_page_config(page_title="Statistical Insights | AgriInsight", layout="wide")
apply_professional_theme()
initialize_session_state()
render_sidebar_dataset_status()

render_page_header(
    title="Statistical Insights & Linear Regression Lab",
    description=(
        "Examine descriptive summaries (mean, median, standard deviation, quartiles), "
        "Ordinary Least Squares (OLS) linear regression diagnostics, and dynamic findings."
    ),
    source_label=st.session_state.get("dataset_source_type"),
)

df = get_active_dataframe()
if df is None or df.empty:
    st.warning("No dataset is loaded. Open **Data Exploration** first.")
    st.stop()

location_col = get_location_column(df)
filtered = df.copy()

f1, f2 = st.columns(2)
if "Crop" in filtered.columns:
    crop_opts = ["All Crops"] + sorted(filtered["Crop"].dropna().astype(str).unique().tolist())
    chosen_crop = f1.selectbox("Filter by Crop", options=crop_opts)
    if chosen_crop != "All Crops":
        filtered = filtered[filtered["Crop"].astype(str) == chosen_crop]

if location_col:
    loc_opts = ["All Locations"] + sorted(
        filtered[location_col].dropna().astype(str).unique().tolist()
    )
    chosen_loc = f2.selectbox(f"Filter by {location_col}", options=loc_opts)
    if chosen_loc != "All Locations":
        filtered = filtered[filtered[location_col].astype(str) == chosen_loc]

if filtered.empty:
    st.info("No records match the current filters.")
    st.stop()

# 1. Descriptive Statistics Table
st.markdown("### 1. Descriptive Statistics (Calculated Dynamically)")
desc_df = compute_descriptive_statistics(filtered)
if desc_df.empty:
    st.info("No numeric variables available for descriptive analysis.")
    st.stop()

st.dataframe(desc_df, use_container_width=True, hide_index=True)

st.divider()

# 2. OLS Regression Analysis
st.markdown("### 2. Simple Linear Regression (OLS via Statsmodels)")
numeric_cols = filtered.select_dtypes(include="number").columns.tolist()

if len(numeric_cols) < 2:
    st.info("At least two numeric columns are required for OLS regression.")
    st.stop()

r1, r2 = st.columns(2)
x_default = (
    numeric_cols.index("Mean_Temperature_C")
    if "Mean_Temperature_C" in numeric_cols
    else 0
)
y_default = (
    numeric_cols.index("Yield_Tonnes_per_Ha")
    if "Yield_Tonnes_per_Ha" in numeric_cols
    else min(1, len(numeric_cols) - 1)
)
x_col = r1.selectbox("Independent Variable (X)", options=numeric_cols, index=x_default)
y_col = r2.selectbox("Dependent Variable (Y)", options=numeric_cols, index=y_default)

if x_col == y_col:
    st.info("Choose two different numeric variables to run linear regression.")
else:
    ols = fit_ols_regression(filtered, x_col, y_col)
    if not ols.get("valid"):
        st.warning(ols.get("message"))
    else:
        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("Observations (n)", ols["n"])
        m2.metric("Slope (β₁)", f"{ols['slope']:.6f}")
        m3.metric("Intercept (β₀)", f"{ols['intercept']:.4f}")
        m4.metric("R²", f"{ols['r_squared']:.4f}")
        m5.metric("Slope p-value", f"{ols['p_value']:.4g}")

        st.markdown(
            f"**Estimated Linear Equation:** `{y_col} = {ols['intercept']:.4f} + ({ols['slope']:.6f}) × {x_col}` "
            f"| Adjusted R² = `{ols['adj_r_squared']:.4f}` | Fit RMSE = `{ols['rmse_fit']:.4f}`"
        )

        g1, g2 = st.columns(2)
        with g1:
            fig_ols = plot_scatter_with_ols(
                filtered,
                x_col=x_col,
                y_col=y_col,
                x_label=x_col,
                y_label=y_col,
                title=f"OLS Linear Fit: {y_col} vs. {x_col}",
                ols_line_df=ols["fitted_df"],
            )
            st.plotly_chart(fig_ols, use_container_width=True)

        with g2:
            resid_fig = px.scatter(
                ols["fitted_df"],
                x="Fitted",
                y="Residual",
                opacity=0.75,
            )
            resid_fig.update_traces(marker={"color": FOREST_GREEN, "size": 7})
            resid_fig.add_hline(y=0, line_dash="dash", line_color="#9E472A")
            resid_fig.update_layout(
                title={"text": "Residuals vs. Fitted Values", "font": {"size": 16, "color": PRIMARY_GREEN}},
                xaxis_title=f"Fitted {y_col}",
                yaxis_title="Residual (Actual - Fitted)",
                plot_bgcolor="#FFFFFF",
                paper_bgcolor="#FFFFFF",
                font={"color": CHARCOAL_TEXT},
            )
            resid_fig.update_xaxes(showgrid=True, gridcolor=GRID_LINE)
            resid_fig.update_yaxes(showgrid=True, gridcolor=GRID_LINE)
            st.plotly_chart(resid_fig, use_container_width=True)

        st.markdown(
            """
            <div class="agri-note-box">
                <strong>Methodological Interpretation & Limitations:</strong>
                A small p-value (&lt; 0.05) indicates that the linear slope differs significantly
                from zero in this dataset, while R² indicates how much variance in Y is linearly
                explained by X alone. Simple single-variable OLS omits confounding variables
                (irrigation, soil fertility, cultivar adoption, and multiple crops) and
                <strong>cannot prove causation</strong>.
            </div>
            """,
            unsafe_allow_html=True,
        )

st.divider()

# 3. Dynamically Computed Summary Bullets (Zero hardcoded numbers)
st.markdown("### 3. Live Statistical Findings for Current Selection")
if "Yield_Tonnes_per_Ha" in filtered.columns and len(filtered) >= 5:
    weather_vars = [
        c
        for c in ["Annual_Rainfall_mm", "Mean_Temperature_C", "Relative_Humidity_pct"]
        if c in filtered.columns
    ]
    for w_var in weather_vars:
        res = compute_pairwise_correlation(filtered, w_var, "Yield_Tonnes_per_Ha")
        if res.get("valid"):
            st.write(
                f"- **{w_var} vs. Yield_Tonnes_per_Ha** (n = {res['n']}): "
                f"Pearson r = `{res['pearson_r']:.4f}` (p = {res['pearson_p']:.4g}, "
                f"{res['pearson_interpretation']}); Spearman ρ = `{res['spearman_rho']:.4f}`."
            )
else:
    st.info("Filter selection requires at least 5 observations with `Yield_Tonnes_per_Ha` to summarize findings.")
