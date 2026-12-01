"""
Page 10: Reports and Downloads.

Generates downloadable CSV, multi-sheet Excel (.xlsx), and Markdown (.md)
analytical reports computed dynamically from the active dataset and session ML results.
"""

import streamlit as st

from utils.data_loader import get_active_dataframe, initialize_session_state
from utils.report_generator import generate_excel_report, generate_markdown_report
from utils.visualization import (
    apply_professional_theme,
    render_page_header,
    render_sidebar_dataset_status,
)


st.set_page_config(page_title="Reports & Downloads | AgriInsight", layout="wide")
apply_professional_theme()
initialize_session_state()
render_sidebar_dataset_status()

render_page_header(
    title="Analytical Reports & Data Exports",
    description=(
        "Export the active cleaned dataset, multi-sheet Excel summary workbooks, "
        "and Markdown statistical reports generated directly from your session data."
    ),
    source_label=st.session_state.get("dataset_source_type"),
)

df = get_active_dataframe()
if df is None or df.empty:
    st.warning("No dataset is loaded. Open **Data Exploration** first.")
    st.stop()

dataset_name = st.session_state.get("dataset_name") or "active_dataset"
citation = st.session_state.get("dataset_citation") or "Not specified"
cleaning_history = st.session_state.get("cleaning_history", [])
ml_results = st.session_state.get("ml_results")

st.markdown("### Report Contents Overview")
c1, c2, c3 = st.columns(3)
c1.metric("Active Rows Exported", f"{len(df):,}")
c2.metric("Cleaning Steps Logged", f"{len(cleaning_history)}")
c3.metric(
    "ML Evaluation Included",
    "Yes" if (ml_results and ml_results.get("valid")) else "No (Train on Page 8 first)",
)

st.divider()

col_csv, col_xlsx, col_md = st.columns(3)

with col_csv:
    st.markdown("#### 1. Active Dataset (CSV)")
    st.write("Exports all rows and columns currently active after any cleaning steps.")
    csv_bytes = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download Active CSV",
        data=csv_bytes,
        file_name="agriinsight_active_dataset.csv",
        mime="text/csv",
        use_container_width=True,
    )

with col_xlsx:
    st.markdown("#### 2. Multi-Sheet Excel Workbook (.xlsx)")
    st.write(
        "Includes Overview, Descriptive Statistics, Pearson Correlation Matrix, "
        "Crop Summary, Regional Summary, and ML Metrics (if trained)."
    )
    excel_bytes = generate_excel_report(df, dataset_name, citation, ml_results)
    st.download_button(
        label="Download Excel Report (.xlsx)",
        data=excel_bytes,
        file_name="agriinsight_analytical_report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True,
    )

with col_md:
    st.markdown("#### 3. Summary Report (Markdown)")
    st.write("Human-readable analytical report suitable for academic documentation.")
    md_text = generate_markdown_report(
        df, dataset_name, citation, cleaning_history, ml_results
    )
    st.download_button(
        label="Download Markdown Report (.md)",
        data=md_text.encode("utf-8"),
        file_name="agriinsight_summary_report.md",
        mime="text/markdown",
        use_container_width=True,
    )

st.divider()
st.markdown("### Live Markdown Report Preview")
st.markdown(md_text)
