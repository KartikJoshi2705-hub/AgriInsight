"""
Page 5: Crop Yield Analysis.

Examines crop-wise production, average and median yields, annual production
trends, yield distributions, and seasonal production breakdowns where available.
"""

import streamlit as st

from utils.analysis import summarize_by_crop, summarize_by_year
from utils.data_loader import (
    get_active_dataframe,
    get_location_column,
    initialize_session_state,
)
from utils.visualization import (
    apply_professional_theme,
    plot_bar_chart,
    plot_box_distribution,
    plot_line_trend,
    render_page_header,
    render_sidebar_dataset_status,
)


st.set_page_config(page_title="Crop Yield Analysis | AgriInsight", layout="wide")
apply_professional_theme()
initialize_session_state()
render_sidebar_dataset_status()

render_page_header(
    title="Crop Yield & Production Analysis",
    description=(
        "Compare crop-wise production totals, average and median yields, multi-year "
        "production trajectories, and seasonal yield breakdowns."
    ),
    source_label=st.session_state.get("dataset_source_type"),
)

df = get_active_dataframe()
if df is None or df.empty:
    st.warning("No dataset is loaded. Open **Data Exploration** first.")
    st.stop()

location_col = get_location_column(df)
filtered = df.copy()

# Filters
f1, f2 = st.columns(2)
if location_col:
    locs = ["All Locations"] + sorted(filtered[location_col].dropna().astype(str).unique().tolist())
    chosen_loc = f1.selectbox(f"Filter by {location_col}", options=locs)
    if chosen_loc != "All Locations":
        filtered = filtered[filtered[location_col].astype(str) == chosen_loc]

if "Year" in filtered.columns:
    yrs = filtered["Year"].dropna()
    if not yrs.empty and int(yrs.min()) < int(yrs.max()):
        yr_range = f2.slider(
            "Year Range",
            min_value=int(yrs.min()),
            max_value=int(yrs.max()),
            value=(int(yrs.min()), int(yrs.max())),
        )
        filtered = filtered[(filtered["Year"] >= yr_range[0]) & (filtered["Year"] <= yr_range[1])]

if filtered.empty:
    st.info("No observations match the selected filters.")
    st.stop()

# 1. Crop-wise Summary Table & Bar Charts
st.markdown("### 1. Crop-Wise Production and Average Yield")
crop_summary = summarize_by_crop(filtered)

if crop_summary.empty:
    st.info("A `Crop` column with yield or production data is needed for crop-wise analysis.")
else:
    st.dataframe(crop_summary, use_container_width=True, hide_index=True)

    b1, b2 = st.columns(2)
    if "Mean_Yield_t_ha" in crop_summary.columns:
        b1.plotly_chart(
            plot_bar_chart(
                crop_summary,
                x_col="Crop",
                y_col="Mean_Yield_t_ha",
                x_label="Crop",
                y_label="Mean Yield (tonnes/hectare)",
                title="Mean Crop Yield Comparison",
            ),
            use_container_width=True,
        )
    if "Total_Production_t" in crop_summary.columns:
        b2.plotly_chart(
            plot_bar_chart(
                crop_summary,
                x_col="Crop",
                y_col="Total_Production_t",
                x_label="Crop",
                y_label="Total Production (metric tonnes)",
                title="Cumulative Production by Crop",
            ),
            use_container_width=True,
        )

st.divider()

# 2. Annual Production and Yield Trends
st.markdown("### 2. Annual Production and Yield Trends")
if "Year" in filtered.columns:
    if "Crop" in filtered.columns and "Production_Tonnes" in filtered.columns:
        yr_crop_prod = (
            filtered.groupby(["Year", "Crop"], as_index=False)["Production_Tonnes"]
            .sum()
            .round(2)
        )
        st.plotly_chart(
            plot_line_trend(
                yr_crop_prod,
                x_col="Year",
                y_col="Production_Tonnes",
                x_label="Calendar Year",
                y_label="Annual Production (metric tonnes)",
                title="Annual Production Trajectory by Crop",
                color_col="Crop",
            ),
            use_container_width=True,
        )
    else:
        yr_summary = summarize_by_year(filtered)
        if not yr_summary.empty and "Total_Production_t" in yr_summary.columns:
            st.plotly_chart(
                plot_line_trend(
                    yr_summary,
                    x_col="Year",
                    y_col="Total_Production_t",
                    x_label="Calendar Year",
                    y_label="Annual Production (metric tonnes)",
                    title="Annual Total Production Trajectory",
                ),
                use_container_width=True,
            )
else:
    st.info("A `Year` column is required to compute annual trends.")

st.divider()

# 3. Yield Distribution & Seasonal Production
c_dist, c_season = st.columns(2)

with c_dist:
    st.markdown("### 3. Crop Yield Distribution")
    if "Crop" in filtered.columns and "Yield_Tonnes_per_Ha" in filtered.columns:
        st.plotly_chart(
            plot_box_distribution(
                filtered,
                x_col="Crop",
                y_col="Yield_Tonnes_per_Ha",
                x_label="Crop",
                y_label="Yield (tonnes/hectare)",
                title="Yield Spread (Median, IQR, and Range) by Crop",
            ),
            use_container_width=True,
        )
    else:
        st.info("Both `Crop` and `Yield_Tonnes_per_Ha` are needed for box-plot comparison.")

with c_season:
    st.markdown("### 4. Seasonal Production Breakdown")
    if "Season" in filtered.columns and "Production_Tonnes" in filtered.columns:
        season_df = (
            filtered.groupby("Season", as_index=False)
            .agg(
                Total_Production_t=("Production_Tonnes", "sum"),
                Mean_Yield_t_ha=("Yield_Tonnes_per_Ha", "mean")
                if "Yield_Tonnes_per_Ha" in filtered.columns
                else ("Production_Tonnes", "count"),
            )
            .round(3)
        )
        st.dataframe(season_df, use_container_width=True, hide_index=True)
        st.plotly_chart(
            plot_bar_chart(
                season_df,
                x_col="Season",
                y_col="Total_Production_t",
                x_label="Growing Season",
                y_label="Total Production (tonnes)",
                title="Production by Growing Season",
            ),
            use_container_width=True,
        )
    else:
        st.info(
            "The active dataset reports annual aggregates (no crop `Season` column such as "
            "Kharif/Rabi). Upload a seasonal dataset (e.g., from data.gov.in) to view "
            "season-wise crop production breakdowns."
        )
