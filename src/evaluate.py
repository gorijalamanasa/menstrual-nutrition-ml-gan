
import pandas as pd
import joblib

from pathlib import Path
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report
)

print("Loading test datasets...")

X_test = pd.read_csv("data/processed/X_test.csv")
y_test = pd.read_csv("data/processed/y_test.csv")

targets = [
    "iron",
    "magnesium",
    "hydration",
    "anti_inflammatory",
    "reduced_sugar",
    "hormone_support"
]

Path("reports").mkdir(parents=True, exist_ok=True)

results = []

for target in targets:

    print(f"\nEvaluating model: {target}")

    model = joblib.load(f"models/{target}_model.pkl")

    actual = y_test[target]
    predicted = model.predict(X_test)
    probabilities = model.predict_proba(X_test)[:, 1]

    accuracy = accuracy_score(actual, predicted)
    precision = precision_score(actual, predicted, zero_division=0)
    recall = recall_score(actual, predicted, zero_division=0)
    f1 = f1_score(actual, predicted, zero_division=0)
    auc = roc_auc_score(actual, probabilities)

    matrix = confusion_matrix(actual, predicted)

    results.append({
        "target": target,
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1_score": f1,
        "roc_auc": auc
    })

    print("Accuracy:", round(accuracy, 4))
    print("Precision:", round(precision, 4))
    print("Recall:", round(recall, 4))
    print("F1 Score:", round(f1, 4))
    print("ROC-AUC:", round(auc, 4))

    print("Confusion Matrix:")
    print(matrix)

    print("\nClassification Report:")
    print(classification_report(actual, predicted, zero_division=0))

results_df = pd.DataFrame(results)

results_df.to_csv(
    "reports/model_evaluation_results.csv",
    index=False
)

print("\nFINAL MODEL EVALUATION RESULTS")
print(results_df.to_string(index=False))

print("\nEvaluation completed successfully!")
print("Results saved in reports/model_evaluation_results.csv")
