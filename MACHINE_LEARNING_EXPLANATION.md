# Machine Learning Explanation — AgriInsight

This document explains how `utils/prediction.py` and `pages/8_ML_Prediction.py` implement, train, validate, and interpret machine learning models.

---

## 1. Problem Formulation: Supervised Regression
We want to estimate a continuous numeric agricultural target—such as **`Yield_Tonnes_per_Ha`** (crop yield) or **`Production_Tonnes`**—using historical predictors such as `Country`, `Region`, `Crop`, `Year`, `Annual_Rainfall_mm`, `Jun_Sep_Rainfall_mm`, `Oct_Mar_Rainfall_mm`, `Mean_Temperature_C`, `Max_Temperature_C`, `Min_Temperature_C`, and `Relative_Humidity_pct`.
Because the target is a continuous number rather than a discrete category, this is a **supervised regression** problem.

---

## 2. Preventing Data Leakage with `train_test_split` and `Pipeline`
A common mistake in beginner ML projects is scaling or encoding the *entire* dataset before splitting into train and test sets. That leaks test-set mean, variance, and category information into training, artificially inflating test scores.

In `utils/prediction.py`:
1. We first drop rows where the target column is missing and require at least **25 observations**.
2. We call `train_test_split(X, y, test_size=test_size, random_state=42)` **before** any preprocessing.
3. All preprocessing lives inside a `sklearn.pipeline.Pipeline` combined with a `ColumnTransformer`:
   - **Numeric features:** `SimpleImputer(strategy="median")` followed by `StandardScaler()` (zero mean, unit variance computed strictly on `X_train`).
   - **Categorical features:** `SimpleImputer(strategy="most_frequent")` followed by `OneHotEncoder(handle_unknown="ignore")` (learns categories strictly from `X_train` and safely ignores unseen categories during inference).
4. `pipeline.fit(X_train, y_train)` learns preprocessing parameters and model weights solely from training data.
5. `pipeline.predict(X_test)` evaluates generalization on unseen test data.

---

## 3. The Three Regression Models

### A. Linear Regression (`LinearRegression`)
- **How it works:** Models the target as a linear weighted combination:
  $$\hat{y} = \beta_0 + \beta_1 x_1 + \beta_2 x_2 + \dots + \beta_p x_p$$
  finding coefficients $\beta$ that minimize the Sum of Squared Residuals (SSR).
- **Strengths:** Fast, transparent, easy to inspect standardized coefficients.
- **Limitations:** Assumes linear, additive relationships; cannot automatically capture curved climate thresholds (e.g., optimal temperature followed by heat stress decline) unless engineered manually.

### B. Decision Tree Regressor (`DecisionTreeRegressor`)
- **How it works:** Recursively partitions the feature space using binary threshold splits (e.g., `Crop == Potatoes`, then `Mean_Temperature_C <= 18.5`) that minimize mean squared error inside each leaf.
- **Controlled Hyperparameter:** `max_depth` limits tree depth to avoid memorizing training noise (overfitting).
- **Strengths:** Captures non-linear thresholds and interactions between Crop, Location, and Weather naturally.
- **Limitations:** A single tree can have high variance (sensitive to small changes in training data).

### C. Random Forest Regressor (`RandomForestRegressor`)
- **How it works:** Builds an ensemble of `n_estimators` Decision Trees, each trained on a bootstrap sample (random sampling with replacement) and a random subset of features at each split, then averages their predictions.
- **Strengths:** Dramatically reduces overfitting compared to a single Decision Tree and handles mixed categorical + weather interactions well.
- **Limitations:** Less directly interpretable than Linear Regression; cannot extrapolate smoothly beyond the target range observed in training data.

---

## 4. Evaluation Metrics (Computed Strictly on `X_test`, `y_test`)

1. **R² (Coefficient of Determination):**
   $$R^2 = 1 - \frac{\sum_{i=1}^{n}(y_i - \hat{y}_i)^2}{\sum_{i=1}^{n}(y_i - \bar{y})^2}$$
   - `1.0` = perfect predictions; `0.0` = no better than predicting the test mean $\bar{y}$; `< 0` = worse than predicting the mean.
2. **MAE (Mean Absolute Error):**
   $$\text{MAE} = \frac{1}{n}\sum_{i=1}^{n}|y_i - \hat{y}_i|$$
   - Measures average prediction error in the exact same unit as the target (e.g., `tonnes/hectare`).
3. **RMSE (Root Mean Squared Error):**
   $$\text{RMSE} = \sqrt{\frac{1}{n}\sum_{i=1}^{n}(y_i - \hat{y}_i)^2}$$
   - Also in target units, but penalizes large prediction mistakes more heavily than MAE because errors are squared before averaging.

---

## 5. Feature Importance & Interpretation Caveats
- For **Decision Tree** and **Random Forest**, `feature_importances_` measures each feature's normalized total reduction in impurity (variance/MSE) across splits.
- For **Linear Regression**, we display the magnitude of standardized coefficients (`|coef_|`) since numeric features were scaled to unit variance.
- **Important Note:** In a multi-crop dataset, `Crop` (e.g., Potatoes vs. Wheat) typically dominates feature importance because tuber crops naturally yield ~20–45 t/ha while cereals yield ~2–8 t/ha. To inspect weather sensitivity alone, filter to a single crop or train without cross-crop differences in mind!
- **Estimate Disclaimer:** Predictions are statistical estimates from historical patterns, never guaranteed agricultural yields.
