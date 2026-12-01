"""
Page 13: Terms and Conditions.

Defines academic purpose, acceptable usage, dataset responsibility,
scientific and machine learning limitations, third-party attributions,
and liability disclaimers.
"""

import streamlit as st

from utils.data_loader import initialize_session_state
from utils.visualization import (
    apply_professional_theme,
    render_page_header,
    render_sidebar_dataset_status,
)


st.set_page_config(page_title="Terms and Conditions | AgriInsight", layout="wide")
apply_professional_theme()
initialize_session_state()
render_sidebar_dataset_status()

render_page_header(
    title="Terms and Conditions",
    description=(
        "Terms governing the academic and analytical use of the AgriInsight platform, "
        "third-party datasets, and statistical/machine learning outputs."
    ),
)

st.markdown(
    """
    ### 1. Platform Purpose
    AgriInsight is an academic data analytics and educational platform created for the study:
    *"Analysis of Crop Yield Data for Understanding Relationships Between Weather Conditions
    and Agricultural Production."* It is intended for coursework, exploratory research, and
    data science demonstration.

    ### 2. Acceptable Usage
    Users agree to use AgriInsight solely for lawful educational, research, and analytical
    purposes. You must not upload malicious files, intentionally malformed payloads, or
    sensitive personally identifiable information (PII) unrelated to agricultural analysis.

    ### 3. Dataset Ownership and User Responsibility
    - Users retain full responsibility for any CSV or Excel files they upload, including
      verifying that they have the right to analyze those datasets and confirming unit
      consistency (e.g., tonnes/hectare, millimeters, degrees Celsius).
    - AgriInsight does not independently audit the authenticity of user-uploaded files.

    ### 4. Data Accuracy Limitations
    - Built-in sample datasets reflect historical public releases from FAOSTAT and NASA POWER
      and carry the inherent limitations of national aggregates and `0.5° × 0.625°` gridded
      meteorological reanalysis estimates.
    - Missing values, spatial aggregation mismatches, and unrecorded agricultural variables
      (irrigation, soil nutrients, fertilizer rates, pests) affect analytical precision.

    ### 5. Machine Learning Prediction Limitations & No Guarantee of Outcomes
    - Statistical regressions and machine learning predictions (Linear Regression, Decision Tree,
      Random Forest) provide **historical pattern-based estimates only**.
    - Predictions must **not** be treated as guaranteed agricultural yields, agronomic prescriptions,
      financial advice, or crop-insurance valuations. No guarantee of agricultural performance or
      real-world outcome is made.

    ### 6. Intellectual Property
    The AgriInsight Python codebase, analytical scripts, and educational documentation are
    created for academic presentation and study. Users may inspect and adapt the code for
    educational use with proper attribution.

    ### 7. Third-Party Dataset Attribution
    - **FAOSTAT (2025) via Our World in Data:** Historical national crop yield and production data.
    - **NASA Langley Research Center (LaRC) POWER Project:** Agroclimatology (`community=AG`)
      historical meteorological observations.
    - **Government of India Open Data (`data.gov.in`):** Referenced as an optional user-upload source.

    ### 8. Limitation of Liability
    The developers and academic authors of AgriInsight provide this software "as is" without
    warranties of any kind. In no event shall the authors be liable for any crop loss, financial
    decision, or operational action taken based on analyses or estimates produced by this tool.

    ### 9. Updates to Terms
    These Terms and Conditions may be updated as the academic project evolves. Continued use of
    the platform indicates acceptance of the current version displayed on this page.

    ### 10. Project Information
    AgriInsight is an academic Python data analytics project. For questions regarding methodology,
    dataset provenance, or implementation details, refer to the **About Project** page and the
    `LEARNING_GUIDE/` documentation included in the repository.
    """
)
