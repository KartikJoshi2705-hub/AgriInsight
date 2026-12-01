"""
Page 1: Interactive Analytical Dashboard.

Displays dynamically computed KPIs, crop yield trajectories, crop-wise
averages, and weather-vs-yield scatter relationships for user-selected filters.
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
    plot_line_trend,
    plot_scatter_with_ols,
    render_page_header,
    render_sidebar_dataset_status,
)


st.set_page_config(page_title="Dashboard | AgriInsight", layout="wide")
apply_professional_theme()
initialize_session_state()
render_sidebar_dataset_status()

render_page_header(
    title="Agricultural & Weather Analytics Dashboard",
    description=(
        "Interactive summary of agricultural production, crop yield, and weather "
        "conditions calculated dynamically from the active dataset."
    ),
    source_label=st.session_state.get("dataset_source_type"),
)

df = get_active_dataframe()
if df is None or df.empty:
    st.warning("No dataset is currently loaded. Go to **Data Exploration** to load data.")
    st.stop()

location_col = get_location_column(df)
filtered_df = df.copy()

# Sidebar / Top Filters
with st.expander("Filter Dashboard Observations", expanded=True):
    f1, f2, f3 = st.columns(3)

    if location_col:
        locations = sorted(filtered_df[location_col].dropna().astype(str).unique().tolist())
        selected_locations = f1.multiselect(
            f"Select {location_col}(s)",
            options=locations,
            default=locations[:5] if len(locations) > 5 else locations,
        )
        if selected_locations:
            filtered_df = filtered_df[
                filtered_df[location_col].astype(str).isin(selected_locations)
            ]

    if "Crop" in filtered_df.columns:
        crops = sorted(filtered_df["Crop"].dropna().astype(str).unique().tolist())
        selected_crops = f2.multiselect(
            "Select Crop(s)",
            options=crops,
            default=crops[:4] if len(crops) > 4 else crops,
        )
        if selected_crops:
            filtered_df = filtered_df[
                filtered_df["Crop"].astype(str).isin(selected_crops)
            ]

    if "Year" in filtered_df.columns:
        valid_years = filtered_df["Year"].dropna()
        if not valid_years.empty:
            min_yr, max_yr = int(valid_years.min()), int(valid_years.max())
            if min_yr < max_yr:
                year_range = f3.slider(
                    "Year Range",
                    min_value=min_yr,
                    max_value=max_yr,
                    value=(min_yr, max_yr),
                )
                filtered_df = filtered_df[
                    (filtered_df["Year"] >= year_range[0])
                    & (filtered_df["Year"] <= year_range[1])
                ]

if filtered_df.empty:
    st.info("No records match the current filter selection. Adjust the filters above.")
    st.stop()

# Dynamically computed KPIs
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Filtered Rows", f"{len(filtered_df):,}")

if "Yield_Tonnes_per_Ha" in filtered_df.columns:
    k2.metric("Mean Yield (t/ha)", f"{filtered_df['Yield_Tonnes_per_Ha'].mean():.2f}")
else:
    k2.metric("Mean Yield", "N/A")

if "Production_Tonnes" in filtered_df.columns:
    total_prod_m = filtered_df["Production_Tonnes"].sum() / 1_000_000.0
    k3.metric("Total Production (M t)", f"{total_prod_m:,.2f}")
else:
    k3.metric("Total Production", "N/A")

if "Annual_Rainfall_mm" in filtered_df.columns:
    k4.metric("Mean Rainfall (mm)", f"{filtered_df['Annual_Rainfall_mm'].mean():,.1f}")
else:
    k4.metric("Mean Rainfall", "N/A")

if "Mean_Temperature_C" in filtered_df.columns:
    k5.metric("Mean Temp (°C)", f"{filtered_df['Mean_Temperature_C'].mean():.2f}")
else:
    k5.metric("Mean Temp", "N/A")

st.divider()

# Row 1 Charts
c1, c2 = st.columns(2)

with c1:
    if "Year" in filtered_df.columns and "Yield_Tonnes_per_Ha" in filtered_df.columns:
        if "Crop" in filtered_df.columns:
            yr_crop = (
                filtered_df.groupby(["Year", "Crop"], as_index=False)["Yield_Tonnes_per_Ha"]
                .mean()
                .round(3)
            )
            fig_trend = plot_line_trend(
                yr_crop,
                x_col="Year",
                y_col="Yield_Tonnes_per_Ha",
                x_label="Calendar Year",
                y_label="Mean Yield (tonnes/hectare)",
                title="Annual Crop Yield Trend by Crop",
                color_col="Crop",
            )
        else:
            yr_summary = summarize_by_year(filtered_df)
            fig_trend = plot_line_trend(
                yr_summary,
                x_col="Year",
                y_col="Mean_Yield_t_ha",
                x_label="Calendar Year",
                y_label="Mean Yield (tonnes/hectare)",
                title="Annual Mean Crop Yield Trend",
            )
        st.plotly_chart(fig_trend, use_container_width=True)
    else:
        st.info("Year and Yield columns are needed to plot annual yield trends.")

with c2:
    crop_summary = summarize_by_crop(filtered_df)
    if not crop_summary.empty and "Mean_Yield_t_ha" in crop_summary.columns:
        fig_bar = plot_bar_chart(
            crop_summary,
            x_col="Crop",
            y_col="Mean_Yield_t_ha",
            x_label="Crop Commodity",
            y_label="Mean Yield (tonnes/hectare)",
            title="Average Yield by Crop (Filtered Selection)",
        )
        st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.info("Crop and Yield columns are needed to compare crop-wise yields.")

# Row 2 Charts
c3, c4 = st.columns(2)

with c3:
    if (
        "Annual_Rainfall_mm" in filtered_df.columns
        and "Yield_Tonnes_per_Ha" in filtered_df.columns
    ):
        fig_rain = plot_scatter_with_ols(
            filtered_df,
            x_col="Annual_Rainfall_mm",
            y_col="Yield_Tonnes_per_Ha",
            x_label="Annual Rainfall (mm)",
            y_label="Crop Yield (tonnes/hectare)",
            title="Annual Rainfall vs. Crop Yield",
            color_col="Crop" if "Crop" in filtered_df.columns else None,
        )
        st.plotly_chart(fig_rain, use_container_width=True)
    else:
        st.info("Rainfall and Yield columns are required for this scatter plot.")

with c4:
    if (
        "Mean_Temperature_C" in filtered_df.columns
        and "Yield_Tonnes_per_Ha" in filtered_df.columns
    ):
        fig_temp = plot_scatter_with_ols(
            filtered_df,
            x_col="Mean_Temperature_C",
            y_col="Yield_Tonnes_per_Ha",
            x_label="Mean Air Temperature (°C)",
            y_label="Crop Yield (tonnes/hectare)",
            title="Mean Temperature vs. Crop Yield",
            color_col="Crop" if "Crop" in filtered_df.columns else None,
        )
        st.plotly_chart(fig_temp, use_container_width=True)
    else:
        st.info("Temperature and Yield columns are required for this scatter plot.")
