# File-by-File Code Explanation — AgriInsight

This guide walks through every Python file in AgriInsight so you can explain what each module does and how functions interact.

---

## 1. Root Entry Point
- **`app.py`**:
  - Configures Streamlit (`st.set_page_config`), applies CSS via `apply_professional_theme()`, calls `initialize_session_state()`, and renders sidebar status via `render_sidebar_dataset_status()`.
  - Displays the academic project introduction, data authenticity notice, live dataset KPIs (`Observations`, `Locations`, `Crops`, `Year Span`, `Mean Yield`), live `summarize_by_crop()` table, and `st.page_link` buttons to all 13 pages.

---

## 2. Utility Modules (`utils/`)

### `utils/data_downloader.py`
- **`AGRICULTURAL_LOCATIONS`**: Dictionary mapping 15 countries to real agricultural-belt coordinates (`lat`, `lon`), ISO codes, and macro-regions.
- **`fetch_nasa_power_monthly()`**: Calls `https://power.larc.nasa.gov/api/temporal/monthly/point`, filters out NASA's month-13 annual summary key, replaces `-999.0` missing sentinels with `None`, and converts `PRECTOTCORR` (mm/day) into monthly mm by multiplying by `calendar.monthrange(year, month)[1]`.
- **`download_and_build_datasets()`**: Downloads FAOSTAT yield & production CSVs, keeps only non-null yield rows, derives `Area_Hectares = Production_Tonnes / Yield_Tonnes_per_Ha`, aggregates monthly NASA weather into annual + seasonal (`Jun_Sep_Rainfall_mm`, `Oct_Mar_Rainfall_mm`) totals, and writes `data/authentic_crop_weather_sample.csv` and `data/nasa_power_monthly_weather.csv`.

### `utils/data_loader.py`
- **`load_csv_or_excel()`**: Reads `.csv` via `pd.read_csv` or `.xlsx/.xls` via `pd.read_excel(..., engine="openpyxl")` and rejects empty files.
- **`auto_standardize_columns()`**: Maps common column aliases (e.g., `State_Name` -> `Region`, `Crop_Year` -> `Year`, `Rainfall` -> `Annual_Rainfall_mm`) without altering values, and computes `Yield_Tonnes_per_Ha` if `Production_Tonnes` and `Area_Hectares > 0` are present without a yield column.
- **`validate_dataset()`**: Returns row/column counts, missing cell totals, duplicate counts, available weather columns, and user-facing warnings (e.g., fewer than 10 rows).
- **`initialize_session_state()`, `set_uploaded_dataset()`, `reset_to_sample_dataset()`, `clear_all_session_data()`, `get_active_dataframe()`**: Manage `raw_df`, `clean_df`, `cleaning_history`, `ml_results`, and provenance metadata in `st.session_state`.

### `utils/data_cleaning.py`
- **`get_missing_value_summary()`**: Audits every column's data type, non-null count, missing count, and missing percentage.
- **`remove_duplicate_rows()`**: Removes exact duplicate rows using `df.drop_duplicates()`.
- **`apply_missing_value_strategy()`**: Executes user-chosen handling (`Drop Rows`, `Mean`, `Median`, `Mode`) on selected columns and returns a log message.
- **`detect_iqr_outliers()` & `handle_outliers_iqr()`**: Computes Q1, Q3, IQR, and `[Q1 - 1.5*IQR, Q3 + 1.5*IQR]` bounds; optionally removes or clips outliers when explicitly triggered.
- **`convert_column_type()` & `compare_before_after()`**: Converts column dtypes safely and reports raw vs. cleaned deltas.

### `utils/analysis.py`
- **`compute_descriptive_statistics()`**: Calculates Count, Mean, Median, Sample Std Dev (`ddof=1`), Min, Q1, Q3, and Max.
- **`compute_correlation_matrix()`**: Computes Pearson or Spearman correlation tables via `df[cols].corr(method=...)`.
- **`compute_pairwise_correlation()`**: Guards against `n < 5` or zero variance, then computes `scipy.stats.pearsonr` and `scipy.stats.spearmanr` with two-sided p-values and plain-English strength labels.
- **`fit_ols_regression()`**: Guards against `n < 6` or zero predictor variance, adds an intercept via `sm.add_constant`, fits `sm.OLS(y, X)`, and returns slope, intercept, R², adjusted R², slope p-value, fit RMSE, and residual DataFrame.
- **`summarize_by_crop()`, `summarize_by_location()`, `summarize_by_year()`**: Dynamic `groupby` aggregations.

### `utils/prediction.py`
- **`get_candidate_features_and_target()`**: Suggests valid numeric targets and available predictor columns.
- **`train_and_evaluate_models()`**: Requires `>= 25` non-null target rows; splits `X_train, X_test, y_train, y_test` first; builds a `ColumnTransformer` (`SimpleImputer` + `StandardScaler` for numerics, `SimpleImputer` + `OneHotEncoder(handle_unknown="ignore")` for categoricals) inside a `Pipeline` for **Linear Regression**, **Decision Tree Regressor**, and **Random Forest Regressor**; evaluates held-out Test `R²`, `MAE`, and `RMSE`; extracts feature importances or standardized coefficients.
- **`predict_from_inputs()` & `save_model_artifact()`**: Predicts single-row estimates and exports `.joblib` pipelines to `models/`.

### `utils/visualization.py`
- Injects clean CSS (`apply_professional_theme()`), renders page headers (`render_page_header()`), sidebar status (`render_sidebar_dataset_status()`), and builds Plotly charts (`plot_scatter_with_ols`, `plot_line_trend`, `plot_bar_chart`, `plot_box_distribution`, `plot_correlation_heatmap`, `plot_actual_vs_predicted`, `plot_geographic_bubble_map`).

### `utils/report_generator.py`
- **`dataframe_to_markdown()`**: Pure-Python Markdown table formatter (no extra dependency needed).
- **`generate_excel_report()` & `generate_markdown_report()`**: Build multi-sheet `.xlsx` bytes and `.md` summaries dynamically from active data and session results.

---

## 3. Application Pages (`pages/`)
- **`1_Dashboard.py`**: Multi-filter executive overview with 5 live KPIs and 4 Plotly charts.
- **`2_Data_Exploration.py`**: CSV/Excel uploader, source instructions, sample restore/clear controls, manual column mapper, preview, and audit tables.
- **`3_Data_Cleaning.py`**: Missing-value audit, imputation/drop controls, duplicate removal, dtype conversion, IQR outlier box plot & handler, and cleaning log.
- **`4_Weather_Analysis.py`**: Rainfall/Temperature/Humidity vs. Yield tabs with OLS fits, multi-year weather lines, and seasonal distributions from `nasa_power_monthly_weather.csv` (or uploaded `Season`).
- **`5_Crop_Yield_Analysis.py`**: Crop-wise yield & production bar charts, multi-year crop production trends, box plots, and seasonal breakdowns.
- **`6_Correlation_Analysis.py`**: Crop/location subgroup filtering, Pearson/Spearman heatmaps, and pairwise significance testing.
- **`7_Regional_Analysis.py`**: Location comparison tables, bar charts, coordinate-based `scatter_geo` / `choropleth` map, and multi-year top-location trends.
- **`8_ML_Prediction.py`**: Model hyperparameter controls, training trigger, test-set metric comparison, Actual vs. Predicted scatter, feature importance chart, model saving, and single-row estimator form.
- **`9_Statistical_Insights.py`**: Descriptive stats table, interactive Statsmodels OLS Regression Lab with Residual vs. Fitted plot, and live dynamic statistical bullets.
- **`10_Reports.py`**: One-click CSV, Excel (`.xlsx`), and Markdown report downloads + live preview.
- **`11_About_Project.py`**, **`12_Privacy_Policy.py`**, **`13_Terms_and_Conditions.py`**: Academic documentation, accurate data retention disclosure with live session clear buttons, and legal/scientific limitation disclaimers.
