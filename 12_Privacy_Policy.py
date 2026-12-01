"""
Page 12: Privacy Policy.

Accurately describes how AgriInsight handles uploaded files, session memory,
external APIs, and user data deletion controls—consistent with actual code behavior.
"""

import streamlit as st

from utils.data_loader import (
    clear_all_session_data,
    initialize_session_state,
    reset_to_sample_dataset,
)
from utils.visualization import (
    apply_professional_theme,
    render_page_header,
    render_sidebar_dataset_status,
)


st.set_page_config(page_title="Privacy Policy | AgriInsight", layout="wide")
apply_professional_theme()
initialize_session_state()
render_sidebar_dataset_status()

render_page_header(
    title="Privacy Policy",
    description=(
        "Transparent disclosure of how AgriInsight processes uploaded datasets, "
        "session state, local artifacts, and external data sources."
    ),
)

st.markdown(
    """
    ### 1. Personal Information Collection
    AgriInsight does **not** collect user accounts, names, email addresses, payment details,
    advertising identifiers, or third-party behavioral analytics trackers.

    ### 2. Uploaded Files and How They Are Processed
    - Users may voluntarily upload `.csv`, `.xlsx`, or `.xls` files on the **Data Exploration** page.
    - Uploaded files are read in memory using `pandas` and `openpyxl` and stored inside
      Streamlit's temporary `st.session_state` on the running Python server so you can explore,
      clean, analyze, and model the data across pages.

    ### 3. Data Retention and Storage Behavior
    - **Uploaded Datasets:** AgriInsight does **not** write user-uploaded CSV or Excel datasets
      into an external database or permanent cloud storage. Session data remains in active
      process memory until you clear it, close/reset the session, or stop the Streamlit server.
    - **Optional Saved ML Models:** On the **ML Prediction** page, if you explicitly click the
      *Save Pipeline to models/* button, the trained scikit-learn pipeline is written locally to
      the `models/` folder on the host machine running the application.
    - **Downloaded Reports:** CSV, Excel, and Markdown exports are generated on demand in memory
      and saved only to your browser's local download folder when you click a download button.
    - **Security Note:** When run locally (`localhost`), data stays on your machine. If deployed
      on an external hosting provider, standard HTTP/TLS and server memory behaviors depend on
      that hosting provider's infrastructure; this application does not apply custom file-level
      encryption to `st.session_state`.

    ### 4. External APIs and Network Usage
    - During interactive usage of the Streamlit web interface, AgriInsight **does not send your
      uploaded files or inputs to any external API**.
    - The built-in sample files in `data/` were fetched offline using `utils/data_downloader.py`
      from public open-data endpoints (Our World in Data FAOSTAT mirror and NASA POWER API).

    ### 5. Managing or Deleting Your Uploaded Data
    You can delete any uploaded dataset and trained model state from your active session at any
    time using the controls below or on the **Data Exploration** page.
    """
)

st.divider()
col1, col2 = st.columns(2)
with col1:
    if st.button("Delete Active Session Data Now", use_container_width=True):
        clear_all_session_data()
        st.success("Active uploaded dataset and session ML results have been cleared.")
        st.rerun()

with col2:
    if st.button("Clear Uploaded Data & Restore Sample Data", use_container_width=True):
        reset_to_sample_dataset()
        st.success("Cleared uploaded data and restored built-in verified sample data.")
        st.rerun()
