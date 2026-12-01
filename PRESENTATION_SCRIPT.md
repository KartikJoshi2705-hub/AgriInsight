# Project Presentation Script — AgriInsight

> Estimated delivery time: 5–7 minutes. Speak naturally and refer to the live application running on `localhost:8501` for demonstrations.

---

## Slide 1: Title and Introduction (45 seconds)

Good morning/afternoon. My project is titled **"Analysis of Crop Yield Data for Understanding Relationships Between Weather Conditions and Agricultural Production."**

I built AgriInsight — a Python-based analytical platform that examines how meteorological variables such as rainfall, temperature, and humidity relate to crop yields across countries and years.

The platform uses verified open-access data from FAOSTAT and NASA POWER, transparent statistical testing, and supervised machine learning models.

---

## Slide 2: Problem Statement (30 seconds)

Agricultural datasets and weather measurements are often published separately — in different formats, with missing records, and in inconsistent units.

Researchers and students need a tool that integrates these sources honestly, cleans them transparently, and distinguishes statistical association from causal proof.

AgriInsight addresses this by combining genuine crop production records with verified climate measurements without fabricating any observations.

---

## Slide 3: Technology Stack (30 seconds)

The project is built entirely in Python using:
- **Streamlit** for the interactive web interface,
- **Pandas and NumPy** for data manipulation,
- **Plotly** for interactive charts,
- **SciPy and Statsmodels** for statistical testing and OLS regression,
- **Scikit-learn** for machine learning pipelines.

All logic is organized into reusable utility modules in the `utils/` directory, with 13 dedicated application pages.

---

## Slide 4: Authentic Data Sources (45 seconds)

The built-in sample dataset contains 2,193 genuine annual crop-weather observations across 15 major agricultural countries, 7 crops, and 24 years from 2000 to 2023.

Crop yields and production come from **FAOSTAT** — the United Nations Food and Agriculture Organization's official statistical database — accessed via Our World in Data.

Monthly weather observations — temperature, precipitation, and humidity — come from **NASA's POWER Agroclimatology API** for representative agricultural zones in each country.

Users can also upload their own CSV or Excel datasets, such as state-wise crop production files from India's data.gov.in portal.

---

## Slide 5: Data Cleaning (30 seconds)

[Demo: Show Data Cleaning page]

AgriInsight provides transparent cleaning controls:
- A column-by-column missing value audit with counts and percentages.
- User-selected handling strategies: drop rows, fill with mean, median, or mode.
- Duplicate removal and IQR outlier inspection with box plots.
- Every action is logged and displayed, so nothing happens silently.

---

## Slide 6: Statistical Analysis (45 seconds)

[Demo: Show Correlation Analysis page]

The platform computes Pearson and Spearman correlation matrices with annotated heatmaps.

For pairwise analysis, it reports correlation coefficients, two-sided p-values, and objective strength interpretations.

On the Statistical Insights page, users can run Ordinary Least Squares regression, see the fitted line equation, R-squared, slope p-value, and a residual diagnostic plot.

An important point I want to emphasize: all correlation pages display an explicit reminder that correlation does not establish causation. Weather is just one of many factors affecting yield.

---

## Slide 7: Machine Learning Models (60 seconds)

[Demo: Show ML Prediction page, click Train]

I implemented three regression models:
1. **Linear Regression** — fits a linear weighted combination of features.
2. **Decision Tree Regressor** — splits data into hierarchical rules.
3. **Random Forest Regressor** — averages many decision trees for stability.

To prevent data leakage, I split the data into training and test sets **before** fitting any scaler or encoder. All preprocessing lives inside a scikit-learn Pipeline.

Models are evaluated strictly on held-out test observations using R-squared, MAE, and RMSE. The platform shows Actual vs. Predicted scatter plots and feature importance charts.

Users can also enter custom input values to generate an estimated prediction, which is explicitly labeled as a statistical estimate — not a guaranteed outcome.

---

## Slide 8: Reports and Exports (20 seconds)

[Demo: Show Reports page]

Users can download:
- The cleaned dataset as CSV,
- A multi-sheet Excel workbook with descriptive statistics, correlation matrices, and ML metrics,
- A Markdown analytical summary report.

All report contents are computed dynamically — nothing is hardcoded.

---

## Slide 9: Limitations and Future Scope (30 seconds)

Key limitations include:
- National crop aggregates paired with single-point weather grid cells.
- Omission of irrigation, soil, fertilizer, and pest data.
- Correlation-based analysis cannot prove weather caused yield changes.

Future improvements could include district-level data integration, soil and fertilizer features, time-series cross-validation, and gradient boosting models.

---

## Slide 10: Conclusion (15 seconds)

AgriInsight demonstrates that agricultural data analytics can be built with authentic data, transparent methods, and readable Python code. Every metric shown is computed live, every model is honestly evaluated, and every limitation is clearly documented.

Thank you. I am happy to answer any questions.
