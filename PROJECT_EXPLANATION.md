# Project Explanation — AgriInsight

**Project Title:** *Analysis of Crop Yield Data for Understanding Relationships Between Weather Conditions and Agricultural Production*

---

## 1. Project Introduction
Agricultural output is tightly linked to climatic conditions—particularly precipitation volume, seasonal rainfall timing, air temperature, and atmospheric humidity. **AgriInsight** is an interactive Python data analytics platform designed to inspect real-world crop yield and meteorological datasets, clean anomalies transparently, run classical statistical hypothesis tests, and evaluate supervised machine learning regression models.

---

## 2. Problem Statement
Raw agricultural and weather datasets from public portals often reside in separate repositories with mismatched formats, missing records, and different units. Students and researchers need a unified, scientifically honest tool that:
- Combines genuine crop productivity records with verified climate measurements without inventing missing values.
- Distinguishes statistical correlation from causal claims.
- Prevents machine learning data leakage when evaluating yield prediction models.

---

## 3. Objectives
1. **Data Integration & Exploration:** Load verified FAOSTAT and NASA POWER datasets or user-uploaded CSV/Excel files with automated schema standardization and manual column mapping.
2. **Transparent Data Cleaning:** Provide explicit missing-value audits, duplicate removal, type conversion, and IQR outlier inspection.
3. **Weather & Crop Analytics:** Quantify annual and seasonal weather trends, crop-wise yields, and regional differences.
4. **Statistical Rigor:** Compute descriptive statistics, Pearson/Spearman correlations with p-values, and OLS linear regressions.
5. **Reproducible Machine Learning:** Compare Linear Regression, Decision Tree, and Random Forest regressors on held-out test splits using R², MAE, and RMSE.

---

## 4. Methodology
1. **Data Acquisition (`utils/data_downloader.py`):** Queries Our World in Data's FAOSTAT crop yield/production CSVs and NASA POWER's Agroclimatology (`community=AG`) monthly API for 15 major agricultural countries (2000–2023).
2. **Validation & Standardization (`utils/data_loader.py`):** Detects canonical columns, derives `Yield_Tonnes_per_Ha` when only `Production` and `Area > 0` are uploaded, and flags small or incomplete datasets.
3. **Cleaning (`utils/data_cleaning.py`):** Applies user-selected imputation or row removal and logs every change in `st.session_state["cleaning_history"]`.
4. **Statistical Analysis (`utils/analysis.py`):** Uses `scipy.stats` and `statsmodels.api.OLS` for pairwise correlations and linear trend estimation.
5. **ML Pipeline (`utils/prediction.py`):** Splits data into training and testing subsets *before* fitting `SimpleImputer`, `StandardScaler`, and `OneHotEncoder` inside a `sklearn.pipeline.Pipeline`.
6. **Reporting (`utils/report_generator.py`):** Exports active CSVs, multi-sheet `.xlsx` workbooks, and Markdown summaries.

---

## 5. System Architecture
AgriInsight follows a clean two-layer Python architecture:
- **Presentation Layer (`app.py` + `pages/1..13`):** Streamlit pages handling filters, tables, Plotly figures, forms, and download buttons.
- **Logic Layer (`utils/*.py`):** Stateless, modular functions operating on DataFrames passed from `st.session_state`.

---

## 6. Dataset Source Documentation
- **Crop Yields & Production:** Food and Agriculture Organization of the United Nations (FAOSTAT, 2025), accessed via Our World in Data (`key-crop-yields`, `wheat-production`, `rice-production`, `maize-production`, `soybean-production`, `potato-production`, `barley-production`, `cassava-production`). Units: `tonnes/hectare` and `tonnes`.
- **Meteorology:** NASA Langley Research Center POWER Project (`community=AG`, v2) for `T2M`, `T2M_MAX`, `T2M_MIN`, `PRECTOTCORR`, and `RH2M` across 15 representative agricultural zones (2000–2023).
- **Sample Coverage:** `2,193` annual merged rows and `4,320` monthly weather rows.

---

## 7. Project Limitations
1. **Spatial Aggregation:** National crop yields are paired with a single `0.5° × 0.625°` weather grid point in a primary agricultural zone per country.
2. **Omitted Agronomic Variables:** Irrigation coverage, soil fertility, fertilizer dosage, pest pressure, and seed cultivar changes are not included in weather-only models.
3. **Temporal Resolution:** Annual FAOSTAT records smooth out short-term extreme weather events (such as heatwaves during flowering or localized floods).
4. **Correlation vs. Causation:** Observational correlations cannot establish causal climate impact.

---

## 8. Future Scope
- Integrating sub-national district crop yields (e.g., from `data.gov.in` with user API key) matched to district-level NASA POWER weather cells.
- Adding soil-type and fertilizer application features alongside multi-year cross-validation (`TimeSeriesSplit`).
- Supporting automated seasonal crop calendar alignment (Kharif vs. Rabi growing windows).
