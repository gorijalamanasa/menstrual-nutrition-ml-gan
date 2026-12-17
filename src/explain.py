
import pandas as pd
import joblib
import shap

from pathlib import Path
import matplotlib.pyplot as plt

print("Loading test dataset...")

X_test = pd.read_csv("data/processed/X_test.csv")

# Use a small sample to make SHAP explanation faster
X_sample = X_test.sample(
    n=min(500, len(X_test)),
    random_state=42
)

targets = [
    "iron",
    "magnesium",
    "hydration",
    "anti_inflammatory",
    "reduced_sugar",
    "hormone_support"
]

Path("reports/shap").mkdir(parents=True, exist_ok=True)

for target in targets:

    print(f"\nGenerating SHAP explanation for: {target}")

    model = joblib.load(f"models/{target}_model.pkl")

    explainer = shap.TreeExplainer(model)

    shap_values = explainer.shap_values(X_sample)

    # Handle different SHAP output formats
    if isinstance(shap_values, list):
        values = shap_values[1]
    elif hasattr(shap_values, "values"):
        values = shap_values.values
        if values.ndim == 3:
            values = values[:, :, 1]
    elif getattr(shap_values, "ndim", 0) == 3:
        values = shap_values[:, :, 1]
    else:
        values = shap_values

    plt.figure(figsize=(10, 6))

    shap.summary_plot(
        values,
        X_sample,
        show=False,
        max_display=15
    )

    plt.title(f"SHAP Feature Importance - {target}")

    plt.tight_layout()

    output_path = f"reports/shap/{target}_shap.png"

    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()

    print("Saved:", output_path)

print("\nSHAP EXPLAINABILITY COMPLETED!")
