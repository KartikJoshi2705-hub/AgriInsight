"""
Machine Learning Training, Evaluation, and Prediction Utilities for AgriInsight.

Implements three supervised regression models using scikit-learn:
1. Linear Regression
2. Decision Tree Regressor
3. Random Forest Regressor

All preprocessing (StandardScaler for numeric features and OneHotEncoder
for categorical features) is wrapped inside a scikit-learn Pipeline and fit
strictly on the training split to prevent data leakage.
"""

from pathlib import Path
from typing import Any
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeRegressor


MODELS_DIR = Path(__file__).resolve().parent.parent / "models"


def get_candidate_features_and_target(df: pd.DataFrame) -> tuple[list[str], list[str]]:
    """
    Identify sensible predictor feature columns and numeric target candidates.

    Args:
        df: Active DataFrame.

    Returns:
        Tuple of (suggested_features, numeric_target_candidates).
    """
    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    preferred_targets = ["Yield_Tonnes_per_Ha", "Production_Tonnes"]
    target_candidates = [c for c in preferred_targets if c in numeric_cols]
    for col in numeric_cols:
        if col not in target_candidates and col not in ("Year", "Latitude", "Longitude"):
            target_candidates.append(col)

    preferred_features = [
        "Country",
        "Region",
        "Crop",
        "Season",
        "Year",
        "Annual_Rainfall_mm",
        "Jun_Sep_Rainfall_mm",
        "Oct_Mar_Rainfall_mm",
        "Mean_Temperature_C",
        "Max_Temperature_C",
        "Min_Temperature_C",
        "Relative_Humidity_pct",
        "Area_Hectares",
    ]
    available_features = [c for c in preferred_features if c in df.columns]
    if not available_features:
        available_features = [c for c in df.columns if c not in target_candidates[:1]]

    return available_features, target_candidates


def train_and_evaluate_models(
    df: pd.DataFrame,
    feature_columns: list[str],
    target_column: str,
    test_size: float = 0.20,
    random_state: int = 42,
    tree_max_depth: int = 8,
    rf_n_estimators: int = 100,
) -> dict[str, Any]:
    """
    Train Linear Regression, Decision Tree, and Random Forest models on a
    train/test split and evaluate them strictly on held-out test observations.

    Args:
        df: Input DataFrame.
        feature_columns: List of predictor column names.
        target_column: Numeric target column name (e.g., Yield_Tonnes_per_Ha).
        test_size: Fraction of rows reserved for testing (between 0.1 and 0.4).
        random_state: Random seed for reproducible train/test splits.
        tree_max_depth: Maximum depth hyperparameter for Decision Tree and Random Forest.
        rf_n_estimators: Number of trees in the Random Forest ensemble.

    Returns:
        Dictionary containing validation status, metrics table, trained pipelines,
        test predictions DataFrame, and feature importance DataFrames.
    """
    if not feature_columns:
        return {"valid": False, "message": "Please select at least one feature column."}

    if target_column not in df.columns:
        return {"valid": False, "message": f"Target column '{target_column}' not found."}

    clean_features = [c for c in feature_columns if c != target_column and c in df.columns]
    if not clean_features:
        return {"valid": False, "message": "No valid predictor columns remain after removing target."}

    working_df = df[clean_features + [target_column]].copy()
    working_df[target_column] = pd.to_numeric(working_df[target_column], errors="coerce")
    working_df = working_df.dropna(subset=[target_column]).reset_index(drop=True)

    # Check minimum dataset size for honest train/test evaluation
    if len(working_df) < 25:
        return {
            "valid": False,
            "message": (
                f"Only {len(working_df)} non-null rows available for '{target_column}'. "
                "At least 25 rows are required to perform a meaningful train-test split "
                "and report test evaluation metrics."
            ),
        }

    X = working_df[clean_features]
    y = working_df[target_column]

    numeric_features = [
        c for c in clean_features if pd.api.types.is_numeric_dtype(X[c])
    ]
    categorical_features = [
        c for c in clean_features if not pd.api.types.is_numeric_dtype(X[c])
    ]

    # Split data BEFORE fitting any scaler, imputer, or encoder to avoid data leakage
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state
    )

    transformers = []
    if numeric_features:
        numeric_pipeline = Pipeline(
            steps=[
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
            ]
        )
        transformers.append(("num", numeric_pipeline, numeric_features))

    if categorical_features:
        categorical_pipeline = Pipeline(
            steps=[
                ("imputer", SimpleImputer(strategy="most_frequent")),
                ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
            ]
        )
        transformers.append(("cat", categorical_pipeline, categorical_features))

    model_definitions = {
        "Linear Regression": LinearRegression(),
        "Decision Tree Regressor": DecisionTreeRegressor(
            max_depth=tree_max_depth, random_state=random_state
        ),
        "Random Forest Regressor": RandomForestRegressor(
            n_estimators=rf_n_estimators,
            max_depth=tree_max_depth,
            random_state=random_state,
            n_jobs=-1,
        ),
    }

    metrics_rows = []
    trained_pipelines = {}
    predictions_dict = {"Actual": y_test.to_numpy(dtype=float)}
    feature_importance_tables = {}

    for model_name, estimator in model_definitions.items():
        preprocessor = ColumnTransformer(transformers=transformers, remainder="drop")
        pipeline = Pipeline(
            steps=[
                ("preprocessor", preprocessor),
                ("regressor", estimator),
            ]
        )

        # Fit strictly on training data
        pipeline.fit(X_train, y_train)
        # Predict strictly on unseen test data
        y_pred = pipeline.predict(X_test)

        r2 = float(r2_score(y_test, y_pred))
        mae = float(mean_absolute_error(y_test, y_pred))
        rmse = float(np.sqrt(mean_squared_error(y_test, y_pred)))

        metrics_rows.append(
            {
                "Model": model_name,
                "Test_R2": round(r2, 4),
                "Test_MAE": round(mae, 4),
                "Test_RMSE": round(rmse, 4),
                "Train_Samples": int(len(X_train)),
                "Test_Samples": int(len(X_test)),
            }
        )
        trained_pipelines[model_name] = pipeline
        predictions_dict[model_name] = np.round(y_pred, 4)

        # Extract feature importance or standardized coefficient magnitude
        fitted_preprocessor = pipeline.named_steps["preprocessor"]
        fitted_regressor = pipeline.named_steps["regressor"]
        feature_names = list(fitted_preprocessor.get_feature_names_out())
        cleaned_names = [
            name.replace("num__", "").replace("cat__", "") for name in feature_names
        ]

        if hasattr(fitted_regressor, "feature_importances_"):
            importances = fitted_regressor.feature_importances_
            imp_df = pd.DataFrame(
                {
                    "Feature": cleaned_names,
                    "Importance": np.round(importances, 4),
                }
            ).sort_values("Importance", ascending=False)
            feature_importance_tables[model_name] = imp_df.reset_index(drop=True)
        elif hasattr(fitted_regressor, "coef_"):
            coefs = np.abs(fitted_regressor.coef_)
            imp_df = pd.DataFrame(
                {
                    "Feature": cleaned_names,
                    "Absolute_Std_Coefficient": np.round(coefs, 4),
                    "Raw_Std_Coefficient": np.round(fitted_regressor.coef_, 4),
                }
            ).sort_values("Absolute_Std_Coefficient", ascending=False)
            feature_importance_tables[model_name] = imp_df.reset_index(drop=True)

    metrics_df = pd.DataFrame(metrics_rows).sort_values("Test_R2", ascending=False).reset_index(drop=True)
    predictions_df = pd.DataFrame(predictions_dict)

    # Record default values for interactive single-row prediction form
    feature_defaults = {}
    for col in clean_features:
        if col in numeric_features:
            feature_defaults[col] = {
                "type": "numeric",
                "min": float(working_df[col].min()),
                "max": float(working_df[col].max()),
                "median": float(working_df[col].median()),
            }
        else:
            unique_vals = sorted(working_df[col].dropna().astype(str).unique().tolist())
            feature_defaults[col] = {
                "type": "categorical",
                "options": unique_vals,
                "default": unique_vals[0] if unique_vals else "",
            }

    best_model_name = str(metrics_df.iloc[0]["Model"])

    return {
        "valid": True,
        "target_column": target_column,
        "feature_columns": clean_features,
        "numeric_features": numeric_features,
        "categorical_features": categorical_features,
        "train_count": int(len(X_train)),
        "test_count": int(len(X_test)),
        "test_size": test_size,
        "metrics_df": metrics_df,
        "best_model_name": best_model_name,
        "trained_pipelines": trained_pipelines,
        "predictions_df": predictions_df,
        "feature_importances": feature_importance_tables,
        "feature_defaults": feature_defaults,
    }


def predict_from_inputs(
    ml_results: dict[str, Any],
    model_name: str,
    user_inputs: dict[str, Any],
) -> float:
    """
    Generate an estimated prediction from a trained pipeline and user input values.

    Args:
        ml_results: Result dictionary returned by train_and_evaluate_models.
        model_name: Name of one of the trained models.
        user_inputs: Dictionary mapping feature names to user-supplied values.

    Returns:
        Estimated numerical prediction.
    """
    pipeline = ml_results["trained_pipelines"][model_name]
    feature_cols = ml_results["feature_columns"]
    input_df = pd.DataFrame([user_inputs])[feature_cols]
    predicted_value = pipeline.predict(input_df)[0]
    return float(predicted_value)


def save_model_artifact(
    pipeline: Pipeline,
    model_name: str,
    target_column: str,
) -> Path:
    """
    Save a trained scikit-learn Pipeline to the models/ directory using joblib.

    Args:
        pipeline: Fitted scikit-learn Pipeline.
        model_name: Name of the model.
        target_column: Name of the predicted target column.

    Returns:
        Path to the saved .joblib artifact.
    """
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    safe_name = model_name.lower().replace(" ", "_")
    safe_target = target_column.lower().replace(" ", "_")
    output_path = MODELS_DIR / f"{safe_name}_{safe_target}.joblib"
    joblib.dump(pipeline, output_path)
    return output_path
