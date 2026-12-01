"""
Page 4: Weather Analysis.

Analyzes relationships between Rainfall, Temperature, Relative Humidity,
and Crop Yield, as well as year-wise weather trends and genuine seasonal
weather variations using NASA POWER monthly observations (or uploaded Season).
"""

import streamlit as st

from utils.analysis import (
    compute_pairwise_correlation,
    fit_ols_regression,
    summarize_by_year,
)
from utils.data_loader import (
    get_active_dataframe,
    get_location_column,
    initialize_session_state,
    load_monthly_weather_dataset,
)
from utils.visualization import (
    apply_professional_theme,
    plot_box_distribution,
    plot_line_trend,
    plot_scatter_with_ols,
    render_page_header,
    render_sidebar_dataset_status,
)


st.set_page_config(page_title="Weather Analysis | AgriInsight", layout="wide")
apply_professional_theme()
initialize_session_state()
render_sidebar_dataset_status()

render_page_header(
    title="Weather Conditions & Crop Yield Analysis",
    description=(
        "Explore rainfall, temperature, and humidity distributions alongside "
        "crop yield, multi-year climate trajectories, and seasonal variations."
    ),
    source_label=st.session_state.get("dataset_source_type"),
)

df = get_active_dataframe()
if df is None or df.empty:
    st.warning("No dataset is currently loaded. Open **Data Exploration** first.")
    st.stop()

location_col = get_location_column(df)
filtered = df.copy()

# Filters
f1, f2, f3 = st.columns(3)
selected_location = None
if location_col:
    locs = ["All Locations"] + sorted(filtered[location_col].dropna().astype(str).unique().tolist())
    selected_location = f1.selectbox(f"Filter by {location_col}", options=locs)
    if selected_location != "All Locations":
        filtered = filtered[filtered[location_col].astype(str) == selected_location]

if "Crop" in filtered.columns:
    crops = ["All Crops"] + sorted(filtered["Crop"].dropna().astype(str).unique().tolist())
    selected_crop = f2.selectbox("Filter by Crop", options=crops)
    if selected_crop != "All Crops":
        filtered = filtered[filtered["Crop"].astype(str) == selected_crop]

if "Year" in filtered.columns:
    yrs = filtered["Year"].dropna()
    if not yrs.empty and int(yrs.min()) < int(yrs.max()):
        yr_range = f3.slider(
            "Year Range",
            min_value=int(yrs.min()),
            max_value=int(yrs.max()),
            value=(int(yrs.min()), int(yrs.max())),
        )
        filtered = filtered[(filtered["Year"] >= yr_range[0]) & (filtered["Year"] <= yr_range[1])]

if filtered.empty:
    st.info("No records match the selected filters.")
    st.stop()

# Section 1: Weather vs Crop Yield Scatter + OLS
st.markdown("### 1. Weather Variables vs. Crop Yield")
weather_tabs = st.tabs(
    ["Rainfall vs. Yield", "Temperature vs. Yield", "Humidity vs. Yield"]
)

weather_specs = [
    ("Annual_Rainfall_mm", "Annual Rainfall (mm)", "Rainfall vs. Crop Yield"),
    ("Mean_Temperature_C", "Mean Air Temperature (°C)", "Temperature vs. Crop Yield"),
    ("Relative_Humidity_pct", "Relative Humidity (%)", "Relative Humidity vs. Crop Yield"),
]

for tab, (w_col, w_label, chart_title) in zip(weather_tabs, weather_specs):
    with tab:
        if w_col not in filtered.columns or "Yield_Tonnes_per_Ha" not in filtered.columns:
            st.info(f"Required columns (`{w_col}` and `Yield_Tonnes_per_Ha`) are not present.")
            continue

        corr_res = compute_pairwise_correlation(filtered, w_col, "Yield_Tonnes_per_Ha")
        ols_res = fit_ols_regression(filtered, w_col, "Yield_Tonnes_per_Ha")

        c_chart, c_stats = st.columns([3, 1])
        with c_chart:
            fig = plot_scatter_with_ols(
                filtered,
                x_col=w_col,
                y_col="Yield_Tonnes_per_Ha",
                x_label=w_label,
                y_label="Crop Yield (tonnes/hectare)",
                title=chart_title,
                color_col="Crop" if "Crop" in filtered.columns else None,
                ols_line_df=ols_res.get("fitted_df") if ols_res.get("valid") else None,
            )
            st.plotly_chart(fig, use_container_width=True)

        with c_stats:
            st.markdown("**Computed Statistics**")
            if corr_res.get("valid"):
                st.metric("Observations (n)", corr_res["n"])
                st.metric("Pearson r", f"{corr_res['pearson_r']:.4f}")
                st.metric("Spearman ρ", f"{corr_res['spearman_rho']:.4f}")
                st.caption(
                    f"Interpretation: {corr_res['pearson_interpretation']} "
                    f"(Pearson p = {corr_res['pearson_p']:.4g})."
                )
            else:
                st.info(corr_res.get("message"))

            if ols_res.get("valid"):
                st.caption(
                    f"OLS R² = {ols_res['r_squared']:.4f} | "
                    f"Slope = {ols_res['slope']:.6f}"
                )

st.divider()

# Section 2: Year-wise Weather Trends
st.markdown("### 2. Year-Wise Weather Trends")
yearly = summarize_by_year(filtered)
if yearly.empty:
    st.info("A `Year` column is required to plot multi-year weather trends.")
else:
    y1, y2, y3 = st.columns(3)
    if "Mean_Rainfall_mm" in yearly.columns:
        y1.plotly_chart(
            plot_line_trend(
                yearly,
                x_col="Year",
                y_col="Mean_Rainfall_mm",
                x_label="Year",
                y_label="Mean Annual Rainfall (mm)",
                title="Annual Rainfall Trend",
            ),
            use_container_width=True,
        )
    if "Mean_Temperature_C" in yearly.columns:
        y2.plotly_chart(
            plot_line_trend(
                yearly,
                x_col="Year",
                y_col="Mean_Temperature_C",
                x_label="Year",
                y_label="Mean Temperature (°C)",
                title="Annual Temperature Trend",
            ),
            use_container_width=True,
        )
    if "Mean_Humidity_pct" in yearly.columns:
        y3.plotly_chart(
            plot_line_trend(
                yearly,
                x_col="Year",
                y_col="Mean_Humidity_pct",
                x_label="Year",
                y_label="Mean Relative Humidity (%)",
                title="Annual Humidity Trend",
            ),
            use_container_width=True,
        )

st.divider()

# Section 3: Seasonal Weather Variations
st.markdown("### 3. Seasonal Weather Variations")

if "Season" in filtered.columns and "Annual_Rainfall_mm" in filtered.columns:
    s1, s2 = st.columns(2)
    s1.plotly_chart(
        plot_box_distribution(
            filtered,
            x_col="Season",
            y_col="Annual_Rainfall_mm",
            x_label="Crop Season",
            y_label="Rainfall (mm)",
            title="Seasonal Rainfall Distribution (Uploaded Data)",
        ),
        use_container_width=True,
    )
    if "Mean_Temperature_C" in filtered.columns:
        s2.plotly_chart(
            plot_box_distribution(
                filtered,
                x_col="Season",
                y_col="Mean_Temperature_C",
                x_label="Crop Season",
                y_label="Temperature (°C)",
                title="Seasonal Temperature Distribution (Uploaded Data)",
            ),
            use_container_width=True,
        )
elif st.session_state.get("is_sample_data"):
    monthly_df = load_monthly_weather_dataset()
    if monthly_df is not None and not monthly_df.empty:
        if selected_location and selected_location != "All Locations":
            monthly_df = monthly_df[monthly_df["Country"] == selected_location]

        st.caption(
            "Using verified NASA POWER monthly meteorological records (4,320 rows, 2000-2023) "
            "across meteorological quarters: DJF, MAM, JJA, SON."
        )
        s1, s2 = st.columns(2)
        s1.plotly_chart(
            plot_box_distribution(
                monthly_df,
                x_col="Season",
                y_col="Rainfall_mm",
                x_label="Meteorological Season",
                y_label="Monthly Rainfall (mm)",
                title="Seasonal Monthly Rainfall Distribution",
            ),
            use_container_width=True,
        )
        s2.plotly_chart(
            plot_box_distribution(
                monthly_df,
                x_col="Season",
                y_col="Temperature_C",
                x_label="Meteorological Season",
                y_label="Monthly Mean Temperature (°C)",
                title="Seasonal Monthly Temperature Distribution",
            ),
            use_container_width=True,
        )

        # Monthly Climatology Profile
        monthly_profile = (
            monthly_df.groupby("Month", as_index=False)[
                ["Rainfall_mm", "Temperature_C", "Humidity_pct"]
            ]
            .mean()
            .round(2)
        )
        st.plotly_chart(
            plot_line_trend(
                monthly_profile,
                x_col="Month",
                y_col="Rainfall_mm",
                x_label="Calendar Month (1 = Jan, 12 = Dec)",
                y_label="Average Monthly Rainfall (mm)",
                title="Average Intra-Annual Rainfall Cycle (Months 1-12)",
            ),
            use_container_width=True,
        )
    else:
        st.info("Monthly seasonal weather file (`nasa_power_monthly_weather.csv`) not found.")
else:
    st.info(
        "The active uploaded dataset does not include a `Season` column. Upload a dataset "
        "with seasonal observations to inspect seasonal weather breakdowns."
    )
