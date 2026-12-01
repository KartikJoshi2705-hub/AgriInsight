"""
Visual Theme, UI Components, and Plotly Chart Builders for AgriInsight.

Follows a restrained, academic agricultural research design:
- Deep agricultural green (#1B4332), forest green (#2D6A4F), warm off-white (#F7F8F4)
- Clean SVG icons (no emoji icons)
- Real dataset-driven Plotly visualizations with labeled axes, units, and tooltips
"""

from typing import Any
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# Consistent agricultural palette
PRIMARY_GREEN = "#1B4332"
FOREST_GREEN = "#2D6A4F"
SAGE_GREEN = "#52796F"
OCHRE_ACCENT = "#B07D3C"
TERRACOTTA_ACCENT = "#9E472A"
SLATE_BLUE = "#3D5A80"
CHARCOAL_TEXT = "#1F2923"
MUTED_TEXT = "#4F5D54"
GRID_LINE = "#E2E7DF"

CROP_PALETTE = [
    "#1B4332",
    "#2D6A4F",
    "#52796F",
    "#B07D3C",
    "#3D5A80",
    "#7F5539",
    "#9E472A",
]

# Minimal clean inline Lucide-style SVGs (strictly no emojis)
SVG_ICONS = {
    "leaf": (
        '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" '
        'stroke="#1B4332" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/>'
        '<path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/></svg>'
    ),
    "database": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" '
        'stroke="#1B4332" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<ellipse cx="12" cy="5" rx="9" ry="3"/>'
        '<path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/>'
        '<path d="M3 12c0 1.66 4 3 9 3s9-1.34 9-3"/></svg>'
    ),
    "info": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" '
        'stroke="#2D6A4F" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/></svg>'
    ),
}


def apply_professional_theme() -> None:
    """
    Inject consistent restrained CSS styling across all Streamlit pages.
    Avoids rounded pill buttons, excessive shadows, glassmorphism, and gradients.
    """
    st.markdown(
        """
        <style>
        .stApp {
            background-color: #F7F8F4;
            color: #1F2923;
        }
        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1220px;
        }
        h1, h2, h3 {
            color: #1B4332;
            font-weight: 600;
            letter-spacing: -0.01em;
        }
        /* Clean rectangular / moderately rounded buttons */
        .stButton > button, .stDownloadButton > button {
            border-radius: 4px !important;
            border: 1px solid #1B4332 !important;
            background-color: #1B4332 !important;
            color: #FFFFFF !important;
            font-weight: 500 !important;
            padding: 0.45rem 1rem !important;
        }
        .stButton > button:hover, .stDownloadButton > button:hover {
            background-color: #2D6A4F !important;
            border-color: #2D6A4F !important;
        }
        /* Clean metric cards */
        div[data-testid="stMetric"] {
            background-color: #FFFFFF;
            border: 1px solid #DCE2D8;
            border-radius: 6px;
            padding: 0.85rem 1rem;
        }
        div[data-testid="stMetricLabel"] {
            color: #4F5D54;
            font-size: 0.85rem;
        }
        div[data-testid="stMetricValue"] {
            color: #1B4332;
            font-size: 1.45rem;
            font-weight: 600;
        }
        .agri-header-box {
            background-color: #FFFFFF;
            border: 1px solid #DCE2D8;
            border-left: 4px solid #1B4332;
            border-radius: 4px;
            padding: 1.15rem 1.35rem;
            margin-bottom: 1.25rem;
        }
        .agri-header-title {
            font-size: 1.55rem;
            font-weight: 600;
            color: #1B4332;
            margin: 0 0 0.3rem 0;
        }
        .agri-header-sub {
            font-size: 0.95rem;
            color: #3E4C43;
            margin: 0;
            line-height: 1.45;
        }
        .agri-badge {
            display: inline-block;
            margin-top: 0.6rem;
            padding: 0.2rem 0.55rem;
            font-size: 0.78rem;
            font-weight: 600;
            border-radius: 3px;
            background-color: #EDF1EA;
            color: #1B4332;
            border: 1px solid #C8D3C4;
        }
        .agri-note-box {
            background-color: #FFFFFF;
            border: 1px solid #DCE2D8;
            border-left: 3px solid #B07D3C;
            border-radius: 4px;
            padding: 0.85rem 1rem;
            font-size: 0.9rem;
            color: #2B362F;
            margin: 0.75rem 0;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_page_header(
    title: str,
    description: str,
    source_label: str | None = None,
) -> None:
    """
    Render a clean, academic page header with optional dataset provenance badge.

    Args:
        title: Page heading text.
        description: Concise explanation of page purpose.
        source_label: Optional active dataset provenance string.
    """
    badge_html = (
        f'<div class="agri-badge">{SVG_ICONS["database"]} &nbsp;{source_label}</div>'
        if source_label
        else ""
    )
    st.markdown(
        f"""
        <div class="agri-header-box">
            <div class="agri-header-title">{SVG_ICONS["leaf"]} &nbsp;{title}</div>
            <p class="agri-header-sub">{description}</p>
            {badge_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_dataset_status() -> None:
    """
    Display active dataset status, row count, and provenance inside the sidebar
    across all pages so the user always knows which data is driving the outputs.
    """
    with st.sidebar:
        st.markdown("### Active Dataset")
        df = st.session_state.get("clean_df")
        source_type = st.session_state.get("dataset_source_type", "No Dataset Loaded")
        dataset_name = st.session_state.get("dataset_name")
        is_sample = st.session_state.get("is_sample_data", False)

        if df is not None:
            st.markdown(f"**Status:** {source_type}")
            if dataset_name:
                st.markdown(f"**File:** `{dataset_name}`")
            st.markdown(f"**Rows:** {len(df):,} | **Columns:** {len(df.columns)}")
            if is_sample:
                st.caption(
                    "Sample Data Note: Verified historical records from FAOSTAT (2025) "
                    "and NASA POWER AG v2 (2000-2023). Upload your own CSV/Excel on "
                    "Data Exploration."
                )
        else:
            st.warning("No dataset loaded. Open Data Exploration to upload or restore sample data.")

        st.divider()
        st.caption(
            "AgriInsight Academic Platform | Statistical association does not "
            "establish causation."
        )


def _apply_chart_layout(fig: go.Figure, title: str, x_label: str, y_label: str) -> go.Figure:
    """
    Apply consistent typography, margins, gridlines, and axis labels to a Plotly figure.

    Args:
        fig: Plotly Figure object.
        title: Descriptive chart title.
        x_label: X-axis title including units.
        y_label: Y-axis title including units.

    Returns:
        Styled Plotly Figure.
    """
    fig.update_layout(
        title={"text": title, "font": {"size": 16, "color": PRIMARY_GREEN}},
        xaxis_title=x_label,
        yaxis_title=y_label,
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font={"color": CHARCOAL_TEXT, "size": 12},
        margin={"l": 55, "r": 25, "t": 55, "b": 50},
        legend={"bgcolor": "rgba(255,255,255,0.85)", "bordercolor": GRID_LINE, "borderwidth": 1},
    )
    fig.update_xaxes(showgrid=True, gridcolor=GRID_LINE, zeroline=False)
    fig.update_yaxes(showgrid=True, gridcolor=GRID_LINE, zeroline=False)
    return fig


def plot_scatter_with_ols(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    x_label: str,
    y_label: str,
    title: str,
    color_col: str | None = None,
    ols_line_df: pd.DataFrame | None = None,
) -> go.Figure:
    """
    Create a scatter plot from real observations with an optional OLS regression line.

    Args:
        df: Source DataFrame.
        x_col: Column for horizontal axis.
        y_col: Column for vertical axis.
        x_label: Label and unit for horizontal axis.
        y_label: Label and unit for vertical axis.
        title: Chart title.
        color_col: Optional categorical column for point coloring.
        ols_line_df: Optional DataFrame containing x_col and 'Fitted' column.

    Returns:
        Plotly Figure object.
    """
    plot_df = df.dropna(subset=[x_col, y_col]).copy()
    fig = px.scatter(
        plot_df,
        x=x_col,
        y=y_col,
        color=color_col if (color_col and color_col in plot_df.columns) else None,
        color_discrete_sequence=CROP_PALETTE,
        opacity=0.78,
        hover_data=[c for c in ["Country", "Region", "Crop", "Year"] if c in plot_df.columns],
    )
    if not color_col:
        fig.update_traces(marker={"color": FOREST_GREEN, "size": 7})

    if ols_line_df is not None and not ols_line_df.empty:
        sorted_line = ols_line_df.sort_values(x_col)
        fig.add_trace(
            go.Scatter(
                x=sorted_line[x_col],
                y=sorted_line["Fitted"],
                mode="lines",
                name="OLS Linear Trend",
                line={"color": TERRACOTTA_ACCENT, "width": 2.5},
            )
        )

    return _apply_chart_layout(fig, title, x_label, y_label)


def plot_line_trend(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    x_label: str,
    y_label: str,
    title: str,
    color_col: str | None = None,
) -> go.Figure:
    """
    Create a time-series or ordered line chart with markers.
    """
    plot_df = df.dropna(subset=[x_col, y_col]).sort_values(x_col)
    fig = px.line(
        plot_df,
        x=x_col,
        y=y_col,
        color=color_col if (color_col and color_col in plot_df.columns) else None,
        markers=True,
        color_discrete_sequence=CROP_PALETTE,
    )
    if not color_col:
        fig.update_traces(line={"color": PRIMARY_GREEN, "width": 2.5})
    return _apply_chart_layout(fig, title, x_label, y_label)


def plot_bar_chart(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    x_label: str,
    y_label: str,
    title: str,
    color_col: str | None = None,
) -> go.Figure:
    """
    Create a clean bar chart using agricultural palette colors.
    """
    plot_df = df.dropna(subset=[x_col, y_col])
    fig = px.bar(
        plot_df,
        x=x_col,
        y=y_col,
        color=color_col if (color_col and color_col in plot_df.columns) else None,
        color_discrete_sequence=CROP_PALETTE,
    )
    if not color_col:
        fig.update_traces(marker_color=FOREST_GREEN)
    return _apply_chart_layout(fig, title, x_label, y_label)


def plot_box_distribution(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    x_label: str,
    y_label: str,
    title: str,
) -> go.Figure:
    """
    Create a box plot comparing distributions across categories (e.g., seasons or crops).
    """
    plot_df = df.dropna(subset=[x_col, y_col])
    fig = px.box(
        plot_df,
        x=x_col,
        y=y_col,
        color=x_col,
        color_discrete_sequence=CROP_PALETTE,
    )
    fig.update_layout(showlegend=False)
    return _apply_chart_layout(fig, title, x_label, y_label)


def plot_correlation_heatmap(corr_matrix: pd.DataFrame, title: str) -> go.Figure:
    """
    Render an annotated correlation matrix heatmap with diverging earth tones.
    """
    fig = px.imshow(
        corr_matrix,
        text_auto=".2f",
        aspect="auto",
        zmin=-1,
        zmax=1,
        color_continuous_scale=[
            [0.0, "#9E472A"],
            [0.5, "#F7F8F4"],
            [1.0, "#1B4332"],
        ],
    )
    fig.update_layout(
        title={"text": title, "font": {"size": 16, "color": PRIMARY_GREEN}},
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        margin={"l": 60, "r": 25, "t": 55, "b": 60},
    )
    return fig


def plot_actual_vs_predicted(
    predictions_df: pd.DataFrame,
    model_name: str,
    unit_label: str,
) -> go.Figure:
    """
    Plot held-out test-set Actual vs Predicted values against the 1:1 ideal reference line.
    """
    actual = predictions_df["Actual"]
    predicted = predictions_df[model_name]

    min_val = float(min(actual.min(), predicted.min()))
    max_val = float(max(actual.max(), predicted.max()))

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=actual,
            y=predicted,
            mode="markers",
            name="Test Observations",
            marker={"color": FOREST_GREEN, "size": 7, "opacity": 0.78},
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[min_val, max_val],
            y=[min_val, max_val],
            mode="lines",
            name="Perfect Prediction (y = x)",
            line={"color": TERRACOTTA_ACCENT, "width": 2, "dash": "dash"},
        )
    )
    return _apply_chart_layout(
        fig,
        f"Test Set Actual vs. Predicted ({model_name})",
        f"Actual ({unit_label})",
        f"Predicted ({unit_label})",
    )


def plot_geographic_bubble_map(
    df: pd.DataFrame,
    metric_col: str,
    metric_label: str,
    title: str,
) -> go.Figure | None:
    """
    Plot real geographic coordinates (Latitude, Longitude) or ISO_Code values
    on a clean world map using Plotly. Returns None if coordinates are unavailable.
    """
    if "Latitude" in df.columns and "Longitude" in df.columns:
        agg_cols = [c for c in ["Country", "Region", "Agro_Zone", "Latitude", "Longitude"] if c in df.columns]
        geo_df = (
            df.dropna(subset=["Latitude", "Longitude", metric_col])
            .groupby(agg_cols, as_index=False)[metric_col]
            .mean()
        )
        if geo_df.empty:
            return None
        geo_df[metric_col] = geo_df[metric_col].round(3)
        fig = px.scatter_geo(
            geo_df,
            lat="Latitude",
            lon="Longitude",
            size=metric_col,
            color=metric_col,
            hover_name="Country" if "Country" in geo_df.columns else None,
            hover_data={c: True for c in geo_df.columns},
            color_continuous_scale=[[0.0, "#D8E2DC"], [0.5, "#52796F"], [1.0, "#1B4332"]],
            projection="natural earth",
        )
        fig.update_layout(
            title={"text": title, "font": {"size": 16, "color": PRIMARY_GREEN}},
            geo={"showland": True, "landcolor": "#F0F2EC", "coastlinecolor": "#B8C4B4"},
            paper_bgcolor="#FFFFFF",
            margin={"l": 15, "r": 15, "t": 50, "b": 15},
            coloraxis_colorbar_title=metric_label,
        )
        return fig

    if "ISO_Code" in df.columns:
        iso_df = (
            df.dropna(subset=["ISO_Code", metric_col])
            .groupby(["ISO_Code"], as_index=False)[metric_col]
            .mean()
        )
        if iso_df.empty:
            return None
        fig = px.choropleth(
            iso_df,
            locations="ISO_Code",
            color=metric_col,
            color_continuous_scale=[[0.0, "#D8E2DC"], [1.0, "#1B4332"]],
        )
        fig.update_layout(
            title={"text": title, "font": {"size": 16, "color": PRIMARY_GREEN}},
            paper_bgcolor="#FFFFFF",
            margin={"l": 15, "r": 15, "t": 50, "b": 15},
        )
        return fig

    return None
