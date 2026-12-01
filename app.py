"""
AgriInsight: Main Application Entry Point.

Project Title:
"Analysis of Crop Yield Data for Understanding Relationships Between
Weather Conditions and Agricultural Production."

Run with:
    streamlit run app.py
"""

import streamlit as st

from utils.analysis import summarize_by_crop
from utils.data_loader import (
    get_active_dataframe,
    get_location_column,
    initialize_session_state,
)
from utils.visualization import (
    apply_professional_theme,
    render_page_header,
    render_sidebar_dataset_status,
)


st.set_page_config(
    page_title="AgriInsight | Agricultural Data Analytics",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_professional_theme()
initialize_session_state()
render_sidebar_dataset_status()

active_df = get_active_dataframe()
source_label = st.session_state.get("dataset_source_type", "No Dataset Loaded")

render_page_header(
    title="AgriInsight: Crop Yield & Weather Analytics Platform",
    description=(
        "Academic Project: Analysis of Crop Yield Data for Understanding Relationships "
        "Between Weather Conditions and Agricultural Production."
    ),
    source_label=source_label,
)

# Direct, academically grounded introduction (no exaggerated marketing language)
st.markdown("### Platform Scope and Methodology")
intro_col1, intro_col2 = st.columns([3, 2])

with intro_col1:
    st.markdown(
        """
        **AgriInsight** is an analytical workspace built with Python, Pandas, SciPy,
        Statsmodels, Scikit-learn, and Plotly to examine how meteorological variables
        (rainfall, temperature, and relative humidity) relate to agricultural production
        and crop yield across regions and years.

        **What you can do on this platform:**
        1. **Inspect and Upload Data:** Work with the verified built-in FAOSTAT + NASA POWER
           sample dataset or upload your own CSV / Excel agricultural dataset.
        2. **Clean Transparently:** Audit missing values, duplicates, and IQR outliers with
           explicit user-selected cleaning methods.
        3. **Analyze Weather & Yield Patterns:** Evaluate annual and seasonal weather trends,
           crop-wise productivity, and state/country comparisons.
        4. **Test Statistical Relationships:** Compute Pearson and Spearman correlations,
           p-values, and Ordinary Least Squares (OLS) linear regressions.
        5. **Train & Evaluate ML Models:** Compare Linear Regression, Decision Tree, and
           Random Forest regressors on held-out test splits without data leakage.
        """
    )

with intro_col2:
    st.markdown(
        """
        <div class="agri-note-box">
            <strong>Data Authenticity & Scientific Integrity Policy</strong><br><br>
            All metrics, charts, correlations, and regression scores displayed across
            AgriInsight are computed dynamically from the active dataset. No fabricated
            observations or hardcoded model metrics are used.<br><br>
            <strong>Default Sample Provenance:</strong><br>
            Crop yields and production from <em>FAOSTAT (2025)</em> via Our World in Data;
            monthly and annual agroclimatology from <em>NASA POWER AG v2</em> (2000-2023).
            Correlation does not establish causation.
        </div>
        """,
        unsafe_allow_html=True,
    )

st.divider()
st.markdown("### Active Dataset Summary")

if active_df is not None and not active_df.empty:
    location_col = get_location_column(active_df)
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Observations", f"{len(active_df):,}")
    m2.metric(
        "Locations",
        f"{active_df[location_col].nunique():,}" if location_col else "N/A",
    )
    m3.metric(
        "Crops",
        f"{active_df['Crop'].nunique():,}" if "Crop" in active_df.columns else "N/A",
    )
    if "Year" in active_df.columns:
        year_series = active_df["Year"].dropna()
        if not year_series.empty:
            m4.metric("Year Span", f"{int(year_series.min())} - {int(year_series.max())}")
        else:
            m4.metric("Year Span", "N/A")
    else:
        m4.metric("Year Span", "N/A")

    if "Yield_Tonnes_per_Ha" in active_df.columns:
        mean_yield = active_df["Yield_Tonnes_per_Ha"].dropna().mean()
        m5.metric("Mean Yield (t/ha)", f"{mean_yield:.2f}")
    else:
        m5.metric("Missing Cells", f"{int(active_df.isna().sum().sum()):,}")

    crop_summary = summarize_by_crop(active_df)
    if not crop_summary.empty:
        st.markdown("#### Crop Overview (Calculated Live from Active Dataset)")
        st.dataframe(crop_summary, use_container_width=True, hide_index=True)
else:
    st.warning(
        "No dataset is currently loaded. Open **Data Exploration** to upload a CSV/Excel "
        "file or restore the verified built-in sample dataset."
    )

st.divider()
st.markdown("### Platform Navigation")

nav_c1, nav_c2, nav_c3 = st.columns(3)
with nav_c1:
    st.markdown("**Data Management & Overview**")
    st.page_link("pages/1_Dashboard.py", label="1. Dashboard")
    st.page_link("pages/2_Data_Exploration.py", label="2. Dataset Upload & Exploration")
    st.page_link("pages/3_Data_Cleaning.py", label="3. Data Cleaning")
    st.page_link("pages/4_Weather_Analysis.py", label="4. Weather Analysis")

with nav_c2:
    st.markdown("**Analytical & ML Modules**")
    st.page_link("pages/5_Crop_Yield_Analysis.py", label="5. Crop Yield Analysis")
    st.page_link("pages/6_Correlation_Analysis.py", label="6. Correlation Analysis")
    st.page_link("pages/7_Regional_Analysis.py", label="7. Regional & State Analysis")
    st.page_link("pages/8_ML_Prediction.py", label="8. Machine Learning Prediction")

with nav_c3:
    st.markdown("**Insights, Reports & Policies**")
    st.page_link("pages/9_Statistical_Insights.py", label="9. Statistical Insights")
    st.page_link("pages/10_Reports.py", label="10. Reports & Downloads")
    st.page_link("pages/11_About_Project.py", label="11. About Project")
    st.page_link("pages/12_Privacy_Policy.py", label="12. Privacy Policy")
    st.page_link("pages/13_Terms_and_Conditions.py", label="13. Terms and Conditions")
