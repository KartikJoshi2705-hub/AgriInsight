# Data Flow Diagram — AgriInsight

This document describes how data moves through the AgriInsight application from source ingestion to final analytical outputs.

---

## High-Level Data Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                        DATA SOURCES                                │
│  ┌────────────────┐  ┌────────────────┐  ┌──────────────────────┐  │
│  │ FAOSTAT (OWID)  │  │ NASA POWER API │  │ User CSV/Excel Upload│  │
│  └───────┬────────┘  └───────┬────────┘  └──────────┬───────────┘  │
│          │                   │                      │              │
│          ▼                   ▼                      │              │
│  data_downloader.py ─────────────────► data/*.csv   │              │
│  (offline preparation)                 (on disk)    │              │
└─────────────────────────────────────────────────────┼──────────────┘
                                                      │
                     ┌────────────────────────────────┘
                     ▼
┌──────────────────────────────────────────────────────────────┐
│                 utils/data_loader.py                          │
│                                                              │
│  load_authentic_sample_dataset()  ──► pd.read_csv(sample)    │
│  load_csv_or_excel(uploaded_file) ──► pd.read_csv / excel    │
│  auto_standardize_columns()       ──► rename aliases         │
│  validate_dataset()               ──► warnings dict          │
│                                                              │
│  ┌──────────────────────────────────────────────────┐        │
│  │ Streamlit session_state                           │        │
│  │   raw_df          ◄── Original loaded DataFrame   │        │
│  │   clean_df        ◄── Current working DataFrame   │        │
│  │   cleaning_history ◄── Log of cleaning actions    │        │
│  │   ml_results      ◄── Trained model results       │        │
│  │   dataset_name, dataset_citation, is_sample_data  │        │
│  └──────────────────────────────────────────────────┘        │
└──────────────────────────────────────────────────────────────┘
            │
            ▼  get_active_dataframe() returns clean_df (or raw_df)
┌──────────────────────────────────────────────────────────────┐
│               ANALYTICAL PROCESSING LAYER                     │
│                                                              │
│  utils/data_cleaning.py                                      │
│    get_missing_value_summary(df) ──► audit table             │
│    apply_missing_value_strategy(df, strategy) ──► cleaned df │
│    detect_iqr_outliers(df, column) ──► outlier stats         │
│    handle_outliers_iqr(df, column, action) ──► cleaned df    │
│    ──► Updates session_state["clean_df"]                     │
│    ──► Appends to session_state["cleaning_history"]          │
│                                                              │
│  utils/analysis.py                                           │
│    compute_descriptive_statistics(df)                        │
│    compute_correlation_matrix(df, cols, method)              │
│    compute_pairwise_correlation(df, x, y) ──► r, ρ, p-vals  │
│    fit_ols_regression(df, x, y) ──► slope, R², residuals    │
│    summarize_by_crop / location / year(df)                   │
│                                                              │
│  utils/prediction.py                                         │
│    train_and_evaluate_models(df, features, target)           │
│      ├─ train_test_split (BEFORE preprocessing)              │
│      ├─ ColumnTransformer(StandardScaler, OneHotEncoder)     │
│      ├─ Pipeline.fit(X_train, y_train)                       │
│      ├─ Pipeline.predict(X_test) ──► R², MAE, RMSE          │
│      └─ ──► Updates session_state["ml_results"]              │
│    predict_from_inputs(ml_results, model, inputs) ──► float  │
│    save_model_artifact(pipeline) ──► models/*.joblib         │
└──────────────────────────────────────────────────────────────┘
            │
            ▼
┌──────────────────────────────────────────────────────────────┐
│               PRESENTATION LAYER (Streamlit Pages)            │
│                                                              │
│  utils/visualization.py                                      │
│    apply_professional_theme() ──► CSS injection              │
│    render_page_header() ──► HTML header box                  │
│    render_sidebar_dataset_status() ──► sidebar info          │
│    plot_scatter_with_ols() ──► Plotly scatter + OLS line     │
│    plot_line_trend() ──► Plotly line chart                   │
│    plot_bar_chart() ──► Plotly bar chart                     │
│    plot_box_distribution() ──► Plotly box plot               │
│    plot_correlation_heatmap() ──► Plotly annotated heatmap   │
│    plot_actual_vs_predicted() ──► Plotly test Actual vs Pred │
│    plot_geographic_bubble_map() ──► Plotly scatter_geo map   │
│                                                              │
│  utils/report_generator.py                                   │
│    generate_excel_report(df, ...) ──► .xlsx bytes            │
│    generate_markdown_report(df, ...) ──► .md string          │
│    ──► st.download_button delivers to user browser           │
│                                                              │
│  pages/1_Dashboard.py ............ KPIs, trend & scatter     │
│  pages/2_Data_Exploration.py ..... Upload, map, preview      │
│  pages/3_Data_Cleaning.py ....... Audit, clean, log          │
│  pages/4_Weather_Analysis.py .... Weather vs Yield + Season  │
│  pages/5_Crop_Yield_Analysis.py . Crop production & yield    │
│  pages/6_Correlation_Analysis.py  Heatmap, pairwise tests    │
│  pages/7_Regional_Analysis.py ... Location comparison + map  │
│  pages/8_ML_Prediction.py ....... Train, evaluate, predict   │
│  pages/9_Statistical_Insights.py  OLS lab + dynamic findings │
│  pages/10_Reports.py ............ CSV, XLSX, MD exports      │
│  pages/11_About_Project.py ...... Academic documentation     │
│  pages/12_Privacy_Policy.py ..... Data handling disclosure    │
│  pages/13_Terms_and_Conditions.py Legal & scientific caveats │
└──────────────────────────────────────────────────────────────┘
```

---

## Key Data Flow Rules

1. **Session State is the Single Source of Truth:** All pages read from `st.session_state["clean_df"]` via `get_active_dataframe()`. This ensures every chart, table, and ML model on every page reflects the same dataset.

2. **Cleaning is Explicit and Logged:** Every modification to `clean_df` on the Data Cleaning page appends a plain-English description to `session_state["cleaning_history"]`. The Reports page includes these in the downloadable Markdown report.

3. **ML Results are Invalidated on Data Change:** Any cleaning action sets `session_state["ml_results"] = None`, forcing the user to re-train after modifying the underlying data. This prevents stale model scores from persisting after the data changes.

4. **No Cross-Page Side Effects:** Utility functions in `utils/` are stateless — they accept DataFrames as arguments and return new DataFrames or result dictionaries. Only the page-level code writes results back into `session_state`.

5. **Raw Data is Preserved:** `session_state["raw_df"]` always holds the originally loaded DataFrame. The user can reset `clean_df` back to `raw_df` at any time on the Data Cleaning page.
