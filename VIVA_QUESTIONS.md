# Viva Questions & Answers — AgriInsight

> 40+ meaningful questions a professor might ask during the project viva, with clear answers that match the actual AgriInsight implementation.

---

### Project Overview

**Q1. What is the title and objective of your project?**
A1. "Analysis of Crop Yield Data for Understanding Relationships Between Weather Conditions and Agricultural Production." The objective is to build an interactive Python analytics platform that explores how rainfall, temperature, and humidity relate to crop yield across countries and years, using real FAOSTAT and NASA POWER data, classical statistics, and machine learning.

**Q2. What datasets does your project use and where do they come from?**
A2. Two verified open-access sources: (1) FAOSTAT (2025) crop yields and production for 7 crops across 15 countries, accessed via Our World in Data's open grapher CSVs; (2) NASA Langley Research Center POWER Agroclimatology API providing monthly temperature (T2M, T2M_MAX, T2M_MIN), precipitation (PRECTOTCORR), and relative humidity (RH2M) for representative agricultural zones (2000–2023).

**Q3. How do you ensure no fake or fabricated data is used?**
A3. The `data_downloader.py` script fetches records directly from upstream public APIs and writes them unchanged to CSV. Missing values are marked as `None` (not replaced with invented numbers). Every chart and metric is computed dynamically from the loaded dataset.

**Q4. Can users upload their own datasets?**
A4. Yes. The Data Exploration page accepts CSV, XLSX, and XLS files via `st.file_uploader`. Uploaded columns are automatically mapped to canonical names (e.g., `rainfall` → `Annual_Rainfall_mm`) without altering values, and a manual mapper is also provided.

---

### Technology & Architecture

**Q5. What Python libraries does the project use and why?**
A5. Streamlit (web UI), Pandas (data manipulation), NumPy (array math), Plotly (interactive charts), SciPy (Pearson/Spearman correlation), Statsmodels (OLS regression), Scikit-learn (ML pipelines), OpenPyXL (Excel I/O), and Requests (HTTP downloads).

**Q6. Explain the two-layer architecture.**
A6. The **Presentation Layer** (`app.py` + `pages/`) handles Streamlit widgets, filters, charts, and session state writes. The **Logic Layer** (`utils/`) contains stateless functions that accept DataFrames as input and return results — they never read or write `st.session_state` directly (except `data_loader.py` which manages session initialization).

**Q7. How does data flow between pages?**
A7. All pages call `get_active_dataframe()` which reads `st.session_state["clean_df"]`. Cleaning, upload, or ML training actions update session state, so every page sees the same data. See `LEARNING_GUIDE/DATA_FLOW.md` for the full diagram.

**Q8. Why did you use Streamlit instead of Flask or Django?**
A8. Streamlit converts Python scripts into interactive web apps without writing HTML, CSS, or JavaScript, making the code easier to explain in an academic setting. It provides built-in widgets (`st.file_uploader`, `st.selectbox`, `st.download_button`) and automatic page reloading.

---

### Data Cleaning

**Q9. How do you handle missing values?**
A9. We first audit them with `get_missing_value_summary()` showing per-column counts and percentages. The user then explicitly selects a strategy: drop rows, fill numeric columns with mean or median, or fill categorical columns with mode. Every action is logged in `cleaning_history`.

**Q10. What is the IQR outlier detection method?**
A10. We compute Q1 (25th percentile) and Q3 (75th percentile), then IQR = Q3 - Q1. Values below Q1 - 1.5×IQR or above Q3 + 1.5×IQR are flagged as statistical outliers. Users can choose to keep, cap, or remove them.

**Q11. Why do you show a warning about cross-crop IQR outliers?**
A11. When multiple crops are mixed (e.g., Potatoes yield ~20 t/ha vs. Wheat ~3 t/ha), high-yielding crops appear as global outliers even though their values are biologically genuine. Filtering by crop first avoids false outlier flags.

**Q12. How do you prevent silent data alteration?**
A12. No cleaning action runs automatically. Every transformation requires the user to click a button, and the resulting change is described in plain English and appended to the cleaning log. The raw original is always preserved in `session_state["raw_df"]`.

---

### Statistical Analysis

**Q13. What is Pearson correlation and how do you compute it?**
A13. Pearson r measures the strength and direction of linear association between two numeric variables. We use `scipy.stats.pearsonr(x, y)` which returns both the coefficient and a two-sided p-value.

**Q14. What is Spearman correlation and when is it preferred?**
A14. Spearman ρ ranks both variables and computes correlation on ranks. It captures monotonic (consistently increasing/decreasing) relationships that need not be linear, and is more robust to outliers. We use `scipy.stats.spearmanr(x, y)`.

**Q15. What does a p-value less than 0.05 mean?**
A15. It means there is less than a 5% probability that the observed correlation arose purely by chance under the null hypothesis of zero correlation. It does NOT mean the relationship is causal.

**Q16. Explain the difference between correlation and causation in your project.**
A16. A high correlation between rainfall and yield shows they co-vary in the data, but cannot prove rainfall caused the yield change. Unmeasured factors (irrigation, fertilizer, soil, pests) may be responsible. We display explicit caveats on every correlation page.

**Q17. What is OLS linear regression?**
A17. Ordinary Least Squares fits a straight line ŷ = β₀ + β₁x by finding coefficients that minimize the sum of squared differences between actual and predicted values. We use `statsmodels.api.OLS` which provides R², adjusted R², slope p-value, and residuals.

**Q18. What does R² = 0.03 mean for Temperature vs. Yield?**
A18. Only 3% of the variation in yield is linearly explained by mean temperature alone. This is expected because national-aggregate yield across mixed crops and countries is driven by many factors beyond a single weather variable.

**Q19. What is a residual plot and why do you show it?**
A19. A residual (actual − fitted) plot shows whether the linear model's errors are randomly scattered or follow a systematic pattern. If residuals fan out or curve, the linear assumption may be violated.

---

### Machine Learning

**Q20. What three ML models did you implement?**
A20. Linear Regression, Decision Tree Regressor (with configurable `max_depth`), and Random Forest Regressor (with configurable `n_estimators` and `max_depth`).

**Q21. What is data leakage and how do you prevent it?**
A21. Data leakage occurs when test-set information (such as column means or category lists) influences training, inflating test scores. We prevent it by calling `train_test_split` BEFORE fitting any `StandardScaler` or `OneHotEncoder`, wrapping all preprocessing inside a `sklearn.pipeline.Pipeline`.

**Q22. Explain the scikit-learn Pipeline used in your project.**
A22. A `ColumnTransformer` applies `SimpleImputer(median) + StandardScaler` to numeric features and `SimpleImputer(most_frequent) + OneHotEncoder(handle_unknown="ignore")` to categorical features. This transformer is chained with the regressor inside a `Pipeline`, so `.fit()` and `.predict()` apply all steps in order.

**Q23. What is R² and how is it computed on the test set?**
A23. R² = 1 − (sum of squared test errors / sum of squared deviations from test mean). A value of 0.98 means 98% of test variance is explained; 0 means no better than predicting the average; negative means worse than the average.

**Q24. What is the difference between MAE and RMSE?**
A24. MAE averages absolute errors equally, while RMSE squares errors before averaging and then takes the square root, penalizing large mistakes more heavily. Both are in the same unit as the target variable.

**Q25. Why does Crop typically dominate feature importance?**
A25. Because tuber crops (Potatoes, Cassava) naturally yield 15–45 t/ha while cereals (Wheat, Barley, Rice) yield 2–8 t/ha. The crop identity explains more variance than any single weather variable. To see weather sensitivity, filter to one crop.

**Q26. Why do you require at least 25 rows for ML training?**
A26. With fewer than 25 rows, a train/test split leaves very few test observations, making R², MAE, and RMSE statistically unreliable and misleading.

**Q27. Can users generate custom predictions?**
A27. Yes. The interactive estimation form on Page 8 lets users input numeric and categorical feature values and generates a point estimate from the selected trained pipeline. The result is explicitly labeled as a statistical estimate, not a guaranteed outcome.

**Q28. How do you save a trained model?**
A28. Using `joblib.dump(pipeline, path)` to serialize the full scikit-learn Pipeline (including preprocessing) to a `.joblib` file inside the `models/` directory.

---

### Visualization & Design

**Q29. Why did you choose Plotly over Matplotlib?**
A29. Plotly creates interactive charts with hover tooltips, zoom, and pan that work inside Streamlit without additional code. Matplotlib generates static images that lack interactivity.

**Q30. What color palette does the project use and why?**
A30. Deep agricultural green (#1B4332), forest green (#2D6A4F), sage (#52796F), ochre (#B07D3C), terracotta (#9E472A), and slate blue (#3D5A80) — restrained earth tones appropriate for a professional agricultural research platform.

**Q31. How do you display geographic data on a map?**
A31. Using `plotly.express.scatter_geo` with real Latitude/Longitude coordinates from NASA POWER queries, or `plotly.express.choropleth` using ISO 3166-1 alpha-3 country codes.

---

### Data Sources & Ethics

**Q32. What is FAOSTAT?**
A32. The Food and Agriculture Organization Corporate Statistical Database, maintained by the United Nations, containing official national agricultural production, trade, and food security statistics.

**Q33. What is NASA POWER?**
A33. NASA's Prediction of Worldwide Energy Resources project, providing satellite-derived and reanalysis-based meteorological data at approximately 0.5° × 0.625° spatial resolution for agroclimatology research.

**Q34. Why is there a spatial scale mismatch limitation?**
A34. FAOSTAT reports national-level annual aggregates, while NASA POWER provides weather for a single grid point in one agricultural zone per country. Sub-national climate variability is averaged out.

**Q35. What does your Privacy Policy cover?**
A35. It accurately states that uploaded files are held in Streamlit's session memory (not saved to external databases), no PII is collected, no external APIs receive uploaded data during interactive use, and users can clear their session data at any time.

---

### Reports & Documentation

**Q36. What export formats are available?**
A36. Three: (1) Active cleaned dataset as CSV, (2) Multi-sheet Excel workbook (.xlsx) with Overview, Descriptive Stats, Correlation Matrix, Crop Summary, Regional Summary, and ML Metrics, (3) Markdown analytical report.

**Q37. Are the report contents hardcoded?**
A37. No. Every table and finding in the exported reports is computed dynamically by `generate_excel_report()` and `generate_markdown_report()` from the active session's `clean_df` and `ml_results`.

**Q38. What happens if ML models haven't been trained when generating a report?**
A38. The ML Evaluation section of the Markdown report states "No machine learning evaluation has been executed in the current session" and the Excel workbook omits the ML_Model_Comparison sheet.

---

### Academic & Conceptual

**Q39. What is the difference between a Decision Tree and a Random Forest?**
A39. A Decision Tree is a single tree that splits data recursively. A Random Forest builds many Decision Trees on bootstrap samples with random feature subsets at each split, then averages their predictions to reduce variance and improve generalization.

**Q40. What is StandardScaler and why is it used?**
A40. StandardScaler transforms each numeric feature to zero mean and unit variance (z-score normalization). This prevents features with large numeric ranges (e.g., Production in millions of tonnes) from dominating distance-based calculations in Linear Regression.

**Q41. What is OneHotEncoder and how does it handle unknown categories?**
A41. OneHotEncoder converts each category (e.g., Crop = "Wheat") into a binary 0/1 column. With `handle_unknown="ignore"`, categories that appear in test data but not in training data produce all-zero rows instead of raising errors.

**Q42. What would you change to improve yield prediction accuracy?**
A42. Add sub-national granularity (district-level yields matched to district-level weather), include irrigation coverage and fertilizer application features, use time-aware cross-validation (`TimeSeriesSplit`) instead of random splits, and try gradient boosting models (XGBoost, LightGBM).

**Q43. Why do you explicitly state predictions are estimates?**
A43. Because ML models learn from historical patterns and cannot account for unprecedented events (new cultivars, policy changes, pandemics, novel pest outbreaks). Presenting predictions as guaranteed outcomes would be scientifically and ethically misleading.

**Q44. How is `session_state` used across pages?**
A44. `st.session_state` is a Streamlit dictionary that persists across page navigations within a single browser session. We store `raw_df`, `clean_df`, `cleaning_history`, `ml_results`, `dataset_name`, `dataset_citation`, and `is_sample_data` so every page sees the same data.

**Q45. What happens when the user clicks "Reset Cleaned Data to Raw Original"?**
A45. `session_state["clean_df"]` is replaced with a copy of `session_state["raw_df"]`, the cleaning history is cleared, and `ml_results` is set to `None` so the user must re-train any models on the restored raw data.
