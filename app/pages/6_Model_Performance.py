
import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(
    page_title="Model Performance",
    page_icon="📊",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parents[2]

EVALUATION_FILE = BASE_DIR / "reports" / "model_evaluation_results.csv"
TRAINING_FILE = BASE_DIR / "reports" / "model_training_results.csv"
SHAP_DIR = BASE_DIR / "reports" / "shap"

st.title("📊 Model Performance & Explainability")
st.write(
    "Evaluation results and SHAP explanations "
    "for the six nutrition recommendation models."
)

st.divider()

# Load evaluation results
if not EVALUATION_FILE.exists():
    st.error("Model evaluation results file not found.")
    st.stop()

evaluation = pd.read_csv(EVALUATION_FILE)

# Load training results
if not TRAINING_FILE.exists():
    st.error("Model training results file not found.")
    st.stop()

training = pd.read_csv(TRAINING_FILE)

# Performance summary
st.header("1. Overall Model Performance")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Mean Accuracy",
        f"{evaluation['accuracy'].mean():.3f}"
    )

with col2:
    st.metric(
        "Mean ROC-AUC",
        f"{evaluation['roc_auc'].mean():.3f}"
    )

with col3:
    st.metric(
        "Number of Models",
        len(evaluation)
    )

st.caption(
    "These are the measured results of the current locally trained "
    "models on the held-out test dataset."
)

st.divider()

# Evaluation table
st.header("2. Detailed Evaluation Results")

display_data = evaluation.copy()

for column in [
    "accuracy", "precision", "recall",
    "f1_score", "roc_auc"
]:
    display_data[column] = display_data[column].round(3)

st.dataframe(
    display_data,
    use_container_width=True,
    hide_index=True
)

st.divider()

# Accuracy comparison
st.header("3. Model Accuracy Comparison")

accuracy_chart = evaluation.set_index("target")[["accuracy"]]
st.bar_chart(accuracy_chart)

# ROC-AUC comparison
st.header("4. ROC-AUC Comparison")

auc_chart = evaluation.set_index("target")[["roc_auc"]]
st.bar_chart(auc_chart)

# Other metrics
st.header("5. Precision, Recall and F1 Score")

other_metrics = evaluation.set_index("target")[
    ["precision", "recall", "f1_score"]
]

st.bar_chart(other_metrics)

st.divider()

# Training details
st.header("6. Model Training & Best Parameters")

training_display = training.copy()
training_display["best_cv_roc_auc"] = (
    training_display["best_cv_roc_auc"].round(3)
)

st.dataframe(
    training_display,
    use_container_width=True,
    hide_index=True
)

st.divider()

# SHAP explanations
st.header("7. SHAP Feature Importance & Explainability")

st.write(
    "SHAP visualizations help explain which input features "
    "influenced each nutrition model."
)

shap_models = [
    ("Iron", "iron_shap.png"),
    ("Magnesium", "magnesium_shap.png"),
    ("Hydration", "hydration_shap.png"),
    ("Anti-inflammatory", "anti_inflammatory_shap.png"),
    ("Reduced Sugar", "reduced_sugar_shap.png"),
    ("Hormone Support", "hormone_support_shap.png")
]

for title, filename in shap_models:

    image_path = SHAP_DIR / filename

    st.subheader(title)

    if image_path.exists():
        st.image(
            str(image_path),
            caption=f"SHAP explanation for {title}",
            use_container_width=True
        )
    else:
        st.warning(f"{filename} not found.")

    st.divider()

# Navigation
if st.button("⬅ Back to Dashboard"):
    st.switch_page("pages/2_Dashboard.py")

st.caption(
    "Research prototype: Results are based on simulated training data "
    "and are not clinically validated."
)
