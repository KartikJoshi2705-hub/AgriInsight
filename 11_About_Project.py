"""
Page 11: About Project.

Documents the academic objectives, methodology, dataset provenance,
technical architecture, known limitations, and project file organization.
"""

import streamlit as st

from utils.data_loader import initialize_session_state
from utils.visualization import (
    apply_professional_theme,
    render_page_header,
    render_sidebar_dataset_status,
)


st.set_page_config(page_title="About Project | AgriInsight", layout="wide")
apply_professional_theme()
initialize_session_state()
render_sidebar_dataset_status()

render_page_header(
    title="About the AgriInsight Project",
    description=(
        "Project Title: Analysis of Crop Yield Data for Understanding Relationships "
        "Between Weather Conditions and Agricultural Production."
    ),
)

st.markdown(
    """
    ### 1. Academic Objective
    **AgriInsight** is an academic agricultural data analytics platform built in Python.
    Its purpose is to analyze historical crop yield, agricultural production, and
    meteorological variables—rainfall, air temperature, and relative humidity—using
    transparent statistical methods and supervised machine learning models.

    ### 2. Core Methodology
    1. **Authentic Data Ingestion:** Loads verified open-access records from FAOSTAT and
       NASA POWER, or user-uploaded CSV/Excel datasets.
    2. **Transparent Data Cleaning:** Inspects missing values, duplicate rows, data types,
       and IQR outliers without silent alteration of observed measurements.
    3. **Exploratory & Regional Analysis:** Evaluates multi-year trends, seasonal weather
       profiles, crop productivity distributions, and spatial patterns.
    4. **Statistical Testing:** Computes descriptive summaries, Pearson linear correlation,
       Spearman rank correlation, two-sided p-values, and Ordinary Least Squares (OLS)
       regressions via SciPy and Statsmodels.
    5. **Machine Learning Evaluation:** Trains Linear Regression, Decision Tree Regressor,
       and Random Forest Regressor pipelines inside `scikit-learn` with strict train/test
       splitting so preprocessing never leaks test-set statistics.

    ### 3. Verified Built-In Sample Data Sources
    - **Crop Yield & Production:** Food and Agriculture Organization of the United Nations
      (FAOSTAT, 2025), accessed via Our World in Data open grapher datasets (2000-2023,
      15 countries, 7 crops).
    - **Meteorological Observations:** NASA Langley Research Center (LaRC) POWER Project
      Agroclimatology API (`community=AG`, v2), providing monthly and annual `T2M`,
      `T2M_MAX`, `T2M_MIN`, `PRECTOTCORR`, and `RH2M` (2000-2023).
    - **Additional User Uploads:** Compatible with state/district datasets exported from
      Government of India Open Data (`https://data.gov.in/`), FAOSTAT, or NASA POWER.

    ### 4. Technology Stack
    - **Interface & Visualization:** Streamlit, Plotly
    - **Data Manipulation:** Pandas, NumPy, OpenPyXL
    - **Statistics & Econometrics:** SciPy, Statsmodels
    - **Machine Learning:** Scikit-learn, Joblib

    ### 5. Known Scientific Limitations
    - National aggregate crop yields compared against single agricultural-belt grid cells
      (`0.5° × 0.625°` NASA POWER resolution) average out sub-national microclimates.
    - Non-climatic agricultural drivers—irrigation, fertilizer input, soil chemistry,
      pest outbreaks, and mechanization—are not captured in weather-only features.
    - Statistical correlation and regression fits describe observed associations and
      **do not prove causation**.
    """
)
