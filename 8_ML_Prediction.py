"""
Page 8: Machine Learning Prediction.

Trains and evaluates three scikit-learn regression models on a strict
train/test split (no data leakage):
1. Linear Regression
2. Decision Tree Regressor
3. Random Forest Regressor

Reports R-squared, MAE, and RMSE strictly on held-out test observations,
visualizes Actual vs Predicted values and feature importance, and offers
an interactive prediction estimator with explicit uncertainty disclaimers.
"""

import streamlit as st

from utils.data_loader import get_active_dataframe, initialize_session_state
from utils.prediction import (
    get_candidate_features_and_target,
    predict_from_inputs,
    save_model_artifact,
    train_and_evaluate_models,
)
from utils.visualization import (
    apply_professional_theme,
    plot_actual_vs_predicted,
    plot_bar_chart,
    render_page_header,
    render_sidebar_dataset_status,
)


st.set_page_config(page_title="ML Prediction | AgriInsight", layout="wide")
apply_professional_theme()
initialize_session_state()
render_sidebar_dataset_status()

render_page_header(
    title="Machine Learning Crop Yield Prediction",
    description=(
        "Train, compare, and inspect Linear Regression, Decision Tree, and Random Forest "
        "models using honest train-test splitting and leak-free scikit-learn pipelines."
    ),
    source_label=st.session_state.get("dataset_source_type"),
)

df = get_active_dataframe()
if df is None or df.empty:
    st.warning("No dataset is loaded. Open **Data Exploration** first.")
    st.stop()

suggested_features, target_candidates = get_candidate_features_and_target(df)
if not target_candidates:
    st.error("No numeric target column (e.g., Yield or Production) was found in the dataset.")
    st.stop()

# Beginner-friendly explanation of models & metrics
with st.expander("How the Machine Learning Models and Metrics Work"):
    st.markdown(
        """
        - **Linear Regression:** Fits a straight-line weighted sum of features. Easy to
          interpret, but assumes linear relationships.
        - **Decision Tree Regressor:** Splits data into hierarchical rules (e.g., by crop,
          region, and rainfall thresholds). Captures non-linear patterns, though deep trees
          can overfit.
        - **Random Forest Regressor:** Averages predictions from many decision trees trained
          on bootstrap samples, reducing variance and improving stability.
        - **Train/Test Split (Anti-Leakage):** Preprocessing (`StandardScaler` and
          `OneHotEncoder`) is fit **only** on training rows. Metrics are measured strictly on
          held-out test rows never seen during training.
        - **R² (Coefficient of Determination):** Proportion of test variance explained (closer
          to 1.0 is better; negative means worse than predicting the average).
        - **MAE (Mean Absolute Error):** Average absolute difference between actual and predicted values.
        - **RMSE (Root Mean Squared Error):** Square root of average squared errors; penalizes large errors more strongly.
        """
    )

# Configuration Panel
st.markdown("### 1. Model Training Configuration")
cfg1, cfg2, cfg3 = st.columns(3)

target_col = cfg1.selectbox("Target Variable to Predict", options=target_candidates)
available_features = [c for c in df.columns if c != target_col]
default_feats = [c for c in suggested_features if c != target_col]
if not default_feats:
    default_feats = available_features[:5]

selected_features = cfg2.multiselect(
    "Predictor Features",
    options=available_features,
    default=default_feats,
)
test_pct = cfg3.slider("Test Split Percentage (%)", min_value=15, max_value=35, value=20, step=5)

hp1, hp2 = st.columns(2)
max_depth = hp1.slider("Tree Max Depth (Decision Tree & Random Forest)", 2, 20, 8)
n_estimators = hp2.slider("Number of Trees (Random Forest)", 25, 250, 100, step=25)

if st.button("Train and Evaluate All 3 Models"):
    with st.spinner("Fitting preprocessing pipelines and evaluating on held-out test split..."):
        results = train_and_evaluate_models(
            df=df,
            feature_columns=selected_features,
            target_column=target_col,
            test_size=test_pct / 100.0,
            tree_max_depth=max_depth,
            rf_n_estimators=n_estimators,
        )
        st.session_state["ml_results"] = results

ml_results = st.session_state.get("ml_results")

if ml_results is None:
    st.info("Configure features above and click **Train and Evaluate All 3 Models** to run genuine training and testing.")
    st.stop()

if not ml_results.get("valid"):
    st.warning(ml_results.get("message", "Training could not proceed."))
    st.stop()

# 2. Evaluation Results
st.divider()
st.markdown("### 2. Held-Out Test Set Evaluation Comparison")
st.write(
    f"Target: `{ml_results['target_column']}` | "
    f"Training Samples: **{ml_results['train_count']:,}** | "
    f"Testing Samples: **{ml_results['test_count']:,}**"
)

metrics_df = ml_results["metrics_df"]
st.dataframe(metrics_df, use_container_width=True, hide_index=True)

m_col1, m_col2 = st.columns(2)
with m_col1:
    st.plotly_chart(
        plot_bar_chart(
            metrics_df,
            x_col="Model",
            y_col="Test_R2",
            x_label="Regression Model",
            y_label="Test Set R² Score",
            title="Test Set R² Comparison Across Models",
        ),
        use_container_width=True,
    )
with m_col2:
    st.plotly_chart(
        plot_bar_chart(
            metrics_df,
            x_col="Model",
            y_col="Test_RMSE",
            x_label="Regression Model",
            y_label=f"Test RMSE ({ml_results['target_column']})",
            title="Test Set RMSE Comparison (Lower is Better)",
        ),
        use_container_width=True,
    )

# 3. Actual vs Predicted & Feature Importance
st.divider()
st.markdown("### 3. Diagnostic Visualizations")
inspect_model = st.selectbox(
    "Select Model to Inspect",
    options=metrics_df["Model"].tolist(),
)

d1, d2 = st.columns(2)
with d1:
    fig_avp = plot_actual_vs_predicted(
        ml_results["predictions_df"],
        model_name=inspect_model,
        unit_label=ml_results["target_column"],
    )
    st.plotly_chart(fig_avp, use_container_width=True)

with d2:
    imp_df = ml_results["feature_importances"].get(inspect_model)
    if imp_df is not None and not imp_df.empty:
        top_imp = imp_df.head(12)
        y_imp_col = top_imp.columns[1]
        fig_imp = plot_bar_chart(
            top_imp,
            x_col="Feature",
            y_col=y_imp_col,
            x_label="Encoded Feature",
            y_label=y_imp_col,
            title=f"Top Feature Drivers ({inspect_model})",
        )
        st.plotly_chart(fig_imp, use_container_width=True)
    else:
        st.info("Feature importance is unavailable for this model configuration.")

if st.button(f"Save '{inspect_model}' Pipeline to models/"):
    saved_path = save_model_artifact(
        ml_results["trained_pipelines"][inspect_model],
        inspect_model,
        ml_results["target_column"],
    )
    st.success(f"Saved trained scikit-learn pipeline to `{saved_path.name}`.")

# 4. Interactive Estimation Form
st.divider()
st.markdown("### 4. Estimate Target Value from Custom Inputs")
st.markdown(
    """
    <div class="agri-note-box">
        <strong>Prediction Disclaimer:</strong> Values generated below are statistical
        estimates produced by the trained regression model from historical patterns. They are
        <strong>not</strong> guaranteed agricultural outcomes and omit unmeasured factors such as
        soil nutrients, irrigation schedules, pests, and cultivar changes.
    </div>
    """,
    unsafe_allow_html=True,
)

pred_model_choice = st.selectbox(
    "Model for Estimation",
    options=metrics_df["Model"].tolist(),
    key="estimator_model_select",
)

user_inputs = {}
input_cols = st.columns(3)
defaults = ml_results["feature_defaults"]

for idx, feat in enumerate(ml_results["feature_columns"]):
    meta = defaults[feat]
    ui_col = input_cols[idx % 3]
    if meta["type"] == "numeric":
        min_v, max_v, med_v = meta["min"], meta["max"], meta["median"]
        if min_v == max_v:
            max_v = min_v + 1.0
        user_inputs[feat] = ui_col.number_input(
            f"{feat}",
            min_value=float(min_v * 0.5) if min_v >= 0 else float(min_v * 1.5),
            max_value=float(max_v * 1.5),
            value=float(med_v),
        )
    else:
        options = meta["options"] or [""]
        user_inputs[feat] = ui_col.selectbox(f"{feat}", options=options)

if st.button("Generate Estimated Prediction"):
    estimate = predict_from_inputs(ml_results, pred_model_choice, user_inputs)
    st.success(
        f"**Estimated {ml_results['target_column']} ({pred_model_choice}):** "
        f"`{estimate:,.4f}` (statistical estimate only, not a guarantee)."
    )
