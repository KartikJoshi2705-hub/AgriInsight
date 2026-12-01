# AgriInsight

**Project Title:** *Analysis of Crop Yield Data for Understanding Relationships Between Weather Conditions and Agricultural Production.*

AgriInsight is a Python-based academic agricultural data analytics and machine learning platform built with **Streamlit**, **Pandas**, **NumPy**, **Plotly**, **SciPy**, **Statsmodels**, **Scikit-learn**, and **OpenPyXL**.

---

## Key Capabilities

1. **Authentic Dataset Ingestion (`2_Data_Exploration.py`):**
   - Ships with verified built-in sample data (`2,193` annual crop-weather observations across `15` countries, `7` crops, `2000–2023`) from **FAOSTAT (2025)** and **NASA POWER AG v2**, plus `4,320` monthly meteorological records for seasonal weather analysis.
   - Supports user-uploaded `.csv`, `.xlsx`, and `.xls` files with automatic and manual column mapping.
2. **Transparent Data Cleaning (`3_Data_Cleaning.py`):**
   - Column-by-column missing value audit, exact duplicate removal, column type conversion, and 1.5×IQR outlier inspection. Every cleaning action is user-selected and logged.
3. **Weather & Crop Yield Analysis (`4_Weather_Analysis.py`, `5_Crop_Yield_Analysis.py`):**
   - Analyzes rainfall, temperature, and humidity against crop yield, multi-year climate trajectories, crop-wise production, and intra-annual seasonal variations.
4. **Statistical & Regional Analysis (`6_Correlation_Analysis.py`, `7_Regional_Analysis.py`, `9_Statistical_Insights.py`):**
   - Computes descriptive statistics, Pearson and Spearman correlation matrices, two-sided p-values, Ordinary Least Squares (OLS) linear regressions, residual plots, and coordinate-based spatial maps.
5. **Machine Learning Prediction (`8_ML_Prediction.py`):**
   - Trains and compares **Linear Regression**, **Decision Tree Regressor**, and **Random Forest Regressor** using leak-free `scikit-learn` pipelines (`ColumnTransformer` + `StandardScaler` + `OneHotEncoder`) evaluated on held-out test splits (`R²`, `MAE`, `RMSE`).
6. **Reporting, Privacy & Terms (`10_Reports.py` – `13_Terms_and_Conditions.py`):**
   - Exports cleaned CSVs, multi-sheet Excel workbooks (`.xlsx`), and Markdown analytical reports generated strictly from session data.

---

## Project Structure

```text
AgriInsight/
├── app.py
├── requirements.txt
├── README.md
├── .streamlit/config.toml
├── pages/
│   ├── 1_Dashboard.py
│   ├── 2_Data_Exploration.py
│   ├── 3_Data_Cleaning.py
│   ├── 4_Weather_Analysis.py
│   ├── 5_Crop_Yield_Analysis.py
│   ├── 6_Correlation_Analysis.py
│   ├── 7_Regional_Analysis.py
│   ├── 8_ML_Prediction.py
│   ├── 9_Statistical_Insights.py
│   ├── 10_Reports.py
│   ├── 11_About_Project.py
│   ├── 12_Privacy_Policy.py
│   └── 13_Terms_and_Conditions.py
├── utils/
│   ├── __init__.py
│   ├── data_downloader.py
│   ├── data_loader.py
│   ├── data_cleaning.py
│   ├── analysis.py
│   ├── visualization.py
│   ├── prediction.py
│   └── report_generator.py
├── data/
│   ├── README.md
│   ├── authentic_crop_weather_sample.csv
│   └── nasa_power_monthly_weather.csv
├── models/
├── assets/
└── LEARNING_GUIDE/
    ├── PROJECT_EXPLANATION.md
    ├── PYTHON_LIBRARIES.md
    ├── CODE_EXPLANATION.md
    ├── MACHINE_LEARNING_EXPLANATION.md
    ├── STATISTICAL_FORMULAS.md
    ├── VIVA_QUESTIONS.md
    ├── PRESENTATION_SCRIPT.md
    └── DATA_FLOW.md
```

---

## Setup and Running Locally

```bash
# 1. Activate the virtual environment (or create one with Python 3.11+)
.venv\Scripts\activate

# 2. Install dependencies if not already installed
pip install -r requirements.txt

# 3. Launch the Streamlit application
streamlit run app.py
```

To re-download the authentic FAOSTAT + NASA POWER sample datasets directly from upstream open-data endpoints:

```bash
python utils/data_downloader.py
```
