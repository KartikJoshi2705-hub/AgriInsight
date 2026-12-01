"""
Page 7: Regional and State-Wise Analysis.

Compares agricultural production, average yield, and meteorological conditions
across countries, geographic regions, or uploaded state/district groupings.
Includes a geographic coordinate map when Latitude/Longitude or ISO codes exist.
"""

import streamlit as st

from utils.analysis import summarize_by_location
from utils.data_loader import (
    get_active_dataframe,
    initialize_session_state,
)
from utils.visualization import (
    apply_professional_theme,
    plot_bar_chart,
    plot_geographic_bubble_map,
    plot_line_trend,
    render_page_header,
    render_sidebar_dataset_status,
)


st.set_page_config(page_title="Regional Analysis | AgriInsight", layout="wide")
apply_professional_theme()
initialize_session_state()
render_sidebar_dataset_status()

render_page_header(
    title="Regional & State-Wise Agricultural Analysis",
    description=(
        "Compare productivity, total output, and climatic baselines across "
        "countries, macro-regions, or uploaded states and districts."
    ),
    source_label=st.session_state.get("dataset_source_type"),
)

df = get_active_dataframe()
if df is None or df.empty:
    st.warning("No dataset is loaded. Open **Data Exploration** first.")
    st.stop()

geo_candidates = [
    c for c in ["Country", "Region", "State", "District", "Agro_Zone"] if c in df.columns
]
if not geo_candidates:
    st.info(
        "No geographic grouping column (`Country`, `Region`, `State`, `District`) "
        "was found in the active dataset."
    )
    st.stop()

f1, f2, f3 = st.columns(3)
group_col = f1.selectbox("Geographic Grouping Column", options=geo_candidates)

filtered = df.copy()
if "Crop" in filtered.columns:
    crop_opts = ["All Crops"] + sorted(filtered["Crop"].dropna().astype(str).unique().tolist())
    chosen_crop = f2.selectbox("Filter by Crop", options=crop_opts)
    if chosen_crop != "All Crops":
        filtered = filtered[filtered["Crop"].astype(str) == chosen_crop]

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
    st.info("No rows match the selected filters.")
    st.stop()

# Regional Summary Table
regional_df = summarize_by_location(filtered, group_col)
st.markdown(f"### 1. Summary by {group_col}")
if regional_df.empty:
    st.info("Insufficient numeric columns to summarize by location.")
    st.stop()

st.dataframe(regional_df, use_container_width=True, hide_index=True)

# Comparative Bar Charts
c1, c2 = st.columns(2)
with c1:
    if "Mean_Yield_t_ha" in regional_df.columns:
        st.plotly_chart(
            plot_bar_chart(
                regional_df,
                x_col=group_col,
                y_col="Mean_Yield_t_ha",
                x_label=group_col,
                y_label="Mean Yield (tonnes/hectare)",
                title=f"Average Crop Yield by {group_col}",
            ),
            use_container_width=True,
        )

with c2:
    if "Total_Production_t" in regional_df.columns:
        st.plotly_chart(
            plot_bar_chart(
                regional_df,
                x_col=group_col,
                y_col="Total_Production_t",
                x_label=group_col,
                y_label="Total Production (metric tonnes)",
                title=f"Total Production by {group_col}",
            ),
            use_container_width=True,
        )

st.divider()

# Real Geographic Visualization
st.markdown("### 2. Spatial Distribution Map (Based on Verified Coordinates)")
metric_options = [
    c
    for c in [
        "Yield_Tonnes_per_Ha",
        "Production_Tonnes",
        "Annual_Rainfall_mm",
        "Mean_Temperature_C",
        "Relative_Humidity_pct",
    ]
    if c in filtered.columns
]
if metric_options:
    chosen_map_metric = st.selectbox("Select Metric for Map Visualization", options=metric_options)
    fig_map = plot_geographic_bubble_map(
        filtered,
        metric_col=chosen_map_metric,
        metric_label=chosen_map_metric,
        title=f"Geographic Distribution of Mean {chosen_map_metric}",
    )
    if fig_map is not None:
        st.plotly_chart(fig_map, use_container_width=True)
        if st.session_state.get("is_sample_data"):
            st.caption(
                "Map markers indicate the exact representative agricultural zone coordinates "
                "queried from NASA POWER AG v2, sized and colored by FAOSTAT / NASA averages."
            )
    else:
        st.info(
            "Geographic coordinates (`Latitude`, `Longitude`) or `ISO_Code` columns are "
            "not present in the uploaded dataset to render a map."
        )

# Multi-year trajectory by region
if "Year" in filtered.columns and "Yield_Tonnes_per_Ha" in filtered.columns:
    st.divider()
    st.markdown(f"### 3. Annual Yield Trajectory by {group_col}")
    top_locs = regional_df[group_col].head(8).tolist()
    trend_df = (
        filtered[filtered[group_col].isin(top_locs)]
        .groupby(["Year", group_col], as_index=False)["Yield_Tonnes_per_Ha"]
        .mean()
        .round(3)
    )
    st.plotly_chart(
        plot_line_trend(
            trend_df,
            x_col="Year",
            y_col="Yield_Tonnes_per_Ha",
            x_label="Year",
            y_label="Mean Yield (tonnes/hectare)",
            title=f"Year-Wise Mean Yield Comparison (Top {len(top_locs)} {group_col}s)",
            color_col=group_col,
        ),
        use_container_width=True,
    )
