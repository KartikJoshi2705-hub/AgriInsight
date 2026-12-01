# Python Libraries Used in AgriInsight

Every imported library in AgriInsight serves a distinct, practical purpose:

| Library | Version / Role | Where Used | Why It Is Needed |
|---|---|---|---|
| **Streamlit** (`streamlit`) | Web Application Framework | `app.py`, `pages/*.py`, `utils/data_loader.py`, `utils/visualization.py` | Turns pure Python scripts into an interactive multi-page web dashboard with file uploaders, filters, session state, and download buttons without writing HTML/JS frontends. |
| **Pandas** (`pandas`) | Tabular Data Processing | `utils/*.py`, `pages/*.py` | Loads CSV/Excel files into `DataFrame` objects, filters rows, groups by Crop/Year/Location, computes aggregations, and manages missing values (`isna`, `dropna`, `fillna`). |
| **NumPy** (`numpy`) | Numerical Arrays & Math | `utils/analysis.py`, `utils/prediction.py`, `utils/visualization.py` | Converts columns into contiguous float arrays for statistical tests and computes square roots (`np.sqrt`), standard deviations, and absolute values efficiently. |
| **Plotly** (`plotly.express`, `plotly.graph_objects`) | Interactive Data Visualization | `utils/visualization.py`, `pages/9_Statistical_Insights.py` | Creates interactive scatter plots, regression trend overlays, box plots, correlation heatmaps, bar charts, and coordinate-based geographic maps with hover tooltips. |
| **SciPy** (`scipy.stats`) | Scientific & Inferential Statistics | `utils/analysis.py` | Provides `stats.pearsonr` and `stats.spearmanr` to compute exact Pearson and Spearman correlation coefficients along with two-sided p-values. |
| **Statsmodels** (`statsmodels.api`) | Econometrics & Regression | `utils/analysis.py` | Fits Ordinary Least Squares (`sm.OLS`) regression models to compute exact intercepts, slopes, R², adjusted R², slope p-values, fitted lines, and residuals. |
| **Scikit-learn** (`sklearn`) | Machine Learning Pipelines | `utils/prediction.py` | Provides `train_test_split`, `ColumnTransformer`, `Pipeline`, `SimpleImputer`, `StandardScaler`, `OneHotEncoder`, `LinearRegression`, `DecisionTreeRegressor`, `RandomForestRegressor`, and test metrics (`r2_score`, `mean_absolute_error`, `mean_squared_error`). |
| **OpenPyXL** (`openpyxl`) | Excel Reader & Writer Engine | `utils/data_loader.py`, `utils/report_generator.py` | Enables Pandas to read uploaded `.xlsx` files and export multi-sheet formatted Excel workbooks on the Reports page. |
| **Requests** (`requests`) | HTTP Client | `utils/data_downloader.py` | Fetches authentic JSON weather payloads from the NASA POWER API during dataset preparation. |
| **Joblib** (`joblib`) | Model Serialization | `utils/prediction.py` | Saves trained `scikit-learn` pipelines cleanly to `.joblib` files inside `models/`. |
| **Pathlib / Calendar / IO** (Python Stdlib) | File Paths, Dates, In-Memory Buffers | `utils/*.py` | Resolves cross-platform Windows/Linux paths (`Path`), calculates exact days per month (`calendar.monthrange`), and writes Excel bytes into memory (`BytesIO`) for download without creating temp files. |
