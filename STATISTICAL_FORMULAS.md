# Statistical Formulas Used in AgriInsight

This document explains every statistical formula implemented in `utils/analysis.py` and referenced across analytical pages.

---

## 1. Descriptive Statistics

### Mean (Arithmetic Average)
$$\bar{x} = \frac{1}{n}\sum_{i=1}^{n} x_i$$
- Sums all observed values and divides by count.
- Sensitive to extreme values (outliers pull the mean toward them).

### Median
- The middle value when observations are sorted in ascending order.
- For even `n`: average of the two middle values.
- More robust to outliers than the mean.

### Sample Standard Deviation
$$s = \sqrt{\frac{1}{n-1}\sum_{i=1}^{n}(x_i - \bar{x})^2}$$
- Measures how spread out the values are around the mean.
- Uses `n - 1` (Bessel's correction) because we are estimating from a sample, not the entire population. This is `ddof=1` in pandas.

### Quartiles (Q1, Q3) and Interquartile Range (IQR)
- **Q1 (25th percentile):** The value below which 25% of observations fall.
- **Q3 (75th percentile):** The value below which 75% of observations fall.
- **IQR = Q3 - Q1:** The range of the middle 50% of observations.
- **Outlier boundaries:** Any value below `Q1 - 1.5 × IQR` or above `Q3 + 1.5 × IQR` is flagged as a statistical outlier by the IQR rule.

---

## 2. Correlation Coefficients

### Pearson Correlation Coefficient (r)
$$r = \frac{\sum_{i=1}^{n}(x_i - \bar{x})(y_i - \bar{y})}{\sqrt{\sum_{i=1}^{n}(x_i - \bar{x})^2} \cdot \sqrt{\sum_{i=1}^{n}(y_i - \bar{y})^2}}$$

- Measures the **strength and direction of linear association** between two numeric variables.
- Range: `-1` (perfect negative linear) to `+1` (perfect positive linear); `0` = no linear association.
- **Interpretation scale used in AgriInsight:**
  - `|r| < 0.10`: Negligible
  - `0.10 ≤ |r| < 0.30`: Weak
  - `0.30 ≤ |r| < 0.50`: Moderate
  - `0.50 ≤ |r| < 0.70`: Moderately strong
  - `|r| ≥ 0.70`: Strong

### Spearman Rank Correlation Coefficient (ρ)
$$\rho = 1 - \frac{6 \sum d_i^2}{n(n^2 - 1)}$$
where $d_i$ is the difference between the ranks of paired observations.

- Measures the **strength and direction of monotonic (rank-order) association**.
- Does not require a linear relationship—captures any consistently increasing or decreasing trend.
- More robust to outliers than Pearson.

### Two-Sided p-value
- Tests the null hypothesis: "There is zero correlation between X and Y in the population."
- A small p-value (< 0.05) means the observed correlation is unlikely to have arisen by chance alone in this sample.
- **A small p-value does NOT prove that X caused Y.**

---

## 3. Ordinary Least Squares (OLS) Linear Regression

### Model
$$\hat{y} = \beta_0 + \beta_1 x$$

- **β₀ (Intercept):** Predicted value of y when x = 0.
- **β₁ (Slope):** Expected change in y for a one-unit increase in x.

### Coefficient Estimation
OLS minimizes the sum of squared residuals:
$$\text{SSR} = \sum_{i=1}^{n}(y_i - \hat{y}_i)^2 = \sum_{i=1}^{n}(y_i - \beta_0 - \beta_1 x_i)^2$$

### R² (Coefficient of Determination)
$$R^2 = 1 - \frac{\text{SSR}}{\text{SST}} = 1 - \frac{\sum(y_i - \hat{y}_i)^2}{\sum(y_i - \bar{y})^2}$$

- Proportion of variance in y explained by the linear fit.
- `R² = 0.30` means 30% of yield variance is linearly explained by the predictor alone.

### Adjusted R²
$$R^2_{\text{adj}} = 1 - \frac{(1 - R^2)(n - 1)}{n - p - 1}$$

- Penalizes for adding predictors that do not improve fit (p = number of predictors).

### RMSE of Fit
$$\text{RMSE} = \sqrt{\frac{1}{n}\sum_{i=1}^{n}(y_i - \hat{y}_i)^2}$$

- Average prediction error in the same unit as the target variable.

### Residual Analysis
- **Residual:** $e_i = y_i - \hat{y}_i$ (actual minus fitted).
- A "Residuals vs. Fitted Values" plot should show no systematic pattern if the linear model is well-specified.

---

## 4. Machine Learning Evaluation Metrics
(Same formulas as Section 3 RMSE, plus MAE)

### Mean Absolute Error (MAE)
$$\text{MAE} = \frac{1}{n}\sum_{i=1}^{n}|y_i - \hat{y}_i|$$

- Average absolute distance between actual and predicted values on the test set.
- Less sensitive to large outlier errors than RMSE.

---

## 5. Critical Caveat: Correlation ≠ Causation
Statistical association (whether measured by Pearson r, Spearman ρ, or OLS R²) describes how two variables co-vary in the observed dataset. It **cannot prove** that changes in rainfall or temperature **caused** changes in crop yield. Unmeasured confounding variables (irrigation, fertilizer, cultivar, farm management) may explain the observed patterns.
