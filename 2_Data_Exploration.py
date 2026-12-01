"""
Page 2: Dataset Upload and Exploration.

Allows users to upload CSV/Excel agricultural datasets, map custom column
names to AgriInsight canonical columns, restore the verified sample dataset,
delete uploaded session data, and inspect descriptive statistics.
"""

import pandas as pd
import streamlit as st

from utils.analysis import compute_descriptive_statistics
from utils.data_cleaning import get_missing_value_summary
from utils.data_loader import (
    CANONICAL_COLUMNS,
    clear_all_session_data,
    get_active_dataframe,
    initialize_session_state,
    load_csv_or_excel,
    reset_to_sample_dataset,
    set_uploaded_dataset,
    validate_dataset,
)
from utils.visualization import (
    apply_professional_theme,
    render_page_header,
    render_sidebar_dataset_status,
)


st.set_page_config(page_title="Data Exploration | AgriInsight", layout="wide")
apply_professional_theme()
initialize_session_state()
render_sidebar_dataset_status()

render_page_header(
    title="Dataset Upload & Exploration",
    description=(
        "Upload authentic CSV or Excel datasets, inspect schema and summary "
        "statistics, or work with the verified FAOSTAT + NASA POWER sample data."
    ),
    source_label=st.session_state.get("dataset_source_type"),
)

# Section 1: Upload or Manage Dataset
tab_upload, tab_sources = st.tabs(
    ["Upload & Manage Active Dataset", "Instructions to Obtain Authentic Datasets"]
)

with tab_upload:
    col_up, col_ctrl = st.columns([2, 1])

    with col_up:
        uploaded_file = st.file_uploader(
            "Upload Agricultural & Weather Dataset (.csv, .xlsx, .xls)",
            type=["csv", "xlsx", "xls"],
        )
        source_note = st.text_input(
            "Dataset Source / Citation (Optional)",
            value="User-uploaded agricultural dataset",
        )
        if uploaded_file is not None:
            if st.button("Load Uploaded Dataset"):
                try:
                    raw_uploaded = load_csv_or_excel(uploaded_file)
                    mapping = set_uploaded_dataset(
                        raw_uploaded,
                        filename=uploaded_file.name,
                        citation=source_note.strip() or "User-uploaded dataset",
                    )
                    st.success(
                        f"Loaded '{uploaded_file.name}' ({len(raw_uploaded):,} rows, "
                        f"{len(raw_uploaded.columns)} columns)."
                    )
                    if mapping:
                        st.info(f"Automatic column standardization applied: {mapping}")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Could not load uploaded file: {exc}")

    with col_ctrl:
        st.markdown("**Session Data Controls**")
        if st.button("Restore Verified Sample Dataset", use_container_width=True):
            restored = reset_to_sample_dataset()
            if restored:
                st.success("Restored verified FAOSTAT + NASA POWER sample dataset.")
                st.rerun()
            else:
                st.error("Built-in sample file not found in data/ directory.")

        if st.button("Clear Active Dataset from Memory", use_container_width=True):
            clear_all_session_data()
            st.info("Active dataset cleared from current browser session.")
            st.rerun()

with tab_sources:
    st.markdown(
        """
        If you want to analyze state-wise, district-wise, or additional country datasets,
        download authentic records directly from these authoritative repositories:

        1. **Government of India Open Data Platform (`https://data.gov.in/`):**
           Search for *"District-wise, season-wise crop production statistics"* or
           *"Sub-divisional monthly rainfall"*. Export as CSV and upload above.
        2. **FAOSTAT (`https://www.fao.org/faostat/`):**
           Under *Production -> Crops and livestock products*, select countries, items,
           elements (*Area harvested*, *Yield*, *Production*), and years, then download CSV.
        3. **NASA POWER Agroclimatology (`https://power.larc.nasa.gov/data-access-viewer/`):**
           Select *Agroclimatology (AG)* community, pick coordinates and parameters
           (`T2M`, `PRECTOTCORR`, `RH2M`), and export monthly or annual CSV.

        > **Sample Data Disclosure:** The default dataset bundled in `data/authentic_crop_weather_sample.csv`
        > contains 2,193 genuine historical records from FAOSTAT (2025) and NASA POWER AG v2
        > (2000-2023 across 15 countries and 7 crops). It is explicitly labeled as Sample Data.
        """
    )

st.divider()

df = get_active_dataframe()
if df is None or df.empty:
    st.info(
        "No dataset is currently loaded in this session. Upload a CSV/Excel file above "
        "or click 'Restore Verified Sample Dataset'."
    )
    st.stop()

# Section 2: Validation & Provenance
validation = validate_dataset(df)
citation = st.session_state.get("dataset_citation", "Not specified")
st.markdown(f"**Active Citation:** {citation}")

m1, m2, m3, m4 = st.columns(4)
m1.metric("Rows", f"{validation['row_count']:,}")
m2.metric("Columns", f"{validation['column_count']}")
m3.metric("Missing Cells", f"{validation['missing_cells']:,}")
m4.metric("Duplicate Rows", f"{validation['duplicate_rows']:,}")

for warning_msg in validation["warnings"]:
    st.warning(warning_msg)

# Section 3: Optional Manual Column Mapper (for custom uploaded files)
with st.expander("Manual Column Mapping (For Custom Uploaded CSV/Excel Files)"):
    st.write(
        "If your uploaded dataset uses different column names than AgriInsight's standard "
        "names, map them below so all analytical pages recognize them cleanly."
    )
    all_cols = ["(Skip / Keep Unmapped)"] + list(df.columns)
    target_canonicals = [
        "Year",
        "Country",
        "Region",
        "Crop",
        "Season",
        "Area_Hectares",
        "Production_Tonnes",
        "Yield_Tonnes_per_Ha",
        "Annual_Rainfall_mm",
        "Mean_Temperature_C",
        "Relative_Humidity_pct",
    ]
    map_selections = {}
    map_cols_ui = st.columns(3)
    for idx, canon in enumerate(target_canonicals):
        ui_col = map_cols_ui[idx % 3]
        default_idx = all_cols.index(canon) if canon in all_cols else 0
        chosen = ui_col.selectbox(
            f"Map to `{canon}`",
            options=all_cols,
            index=default_idx,
            key=f"mapper_{canon}",
        )
        if chosen != "(Skip / Keep Unmapped)" and chosen != canon:
            map_selections[chosen] = canon

    if st.button("Apply Column Mapping"):
        if map_selections:
            updated_df = df.rename(columns=map_selections)
            st.session_state["clean_df"] = updated_df
            st.session_state["raw_df"] = updated_df.copy()
            st.success(f"Renamed columns: {map_selections}")
            st.rerun()
        else:
            st.info("No column renamings selected.")

# Section 4: Data Preview, Schema, and Descriptive Statistics
st.markdown("### Dataset Preview")
preview_rows = st.slider("Number of preview rows", min_value=5, max_value=100, value=15)
st.dataframe(df.head(preview_rows), use_container_width=True, hide_index=True)

col_schema, col_stats = st.columns([1, 2])
with col_schema:
    st.markdown("### Column Audit")
    audit_df = get_missing_value_summary(df)
    st.dataframe(audit_df, use_container_width=True, hide_index=True)

with col_stats:
    st.markdown("### Numeric Descriptive Statistics")
    desc_df = compute_descriptive_statistics(df)
    if not desc_df.empty:
        st.dataframe(desc_df, use_container_width=True, hide_index=True)
    else:
        st.info("No numeric columns available.")
