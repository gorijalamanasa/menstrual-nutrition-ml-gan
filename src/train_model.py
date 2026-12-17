
import pandas as pd
import joblib

from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GridSearchCV, StratifiedKFold

print("Loading preprocessed datasets...")

X_train = pd.read_csv("data/processed/X_train.csv")
y_train = pd.read_csv("data/processed/y_train.csv")

targets = [
    "iron",
    "magnesium",
    "hydration",
    "anti_inflammatory",
    "reduced_sugar",
    "hormone_support"
]

param_grid = {
    "n_estimators": [100, 200],
    "max_depth": [10, 15],
    "min_samples_split": [5],
    "min_samples_leaf": [2]
}

cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

Path("models").mkdir(parents=True, exist_ok=True)
Path("reports").mkdir(parents=True, exist_ok=True)

results = []

print("Training data:", X_train.shape)
print("Starting hyperparameter tuning...")

for target in targets:

    print(f"\nTraining model for: {target}")

    y = y_train[target]

    if y.nunique() != 2:
        raise ValueError(
            f"{target} must contain both classes 0 and 1."
        )

    model = RandomForestClassifier(
        random_state=42,
        n_jobs=-1,
        class_weight="balanced"
    )

    grid_search = GridSearchCV(
        estimator=model,
        param_grid=param_grid,
        cv=cv,
        scoring="roc_auc",
        n_jobs=-1,
        verbose=1
    )

    grid_search.fit(X_train, y)

    best_model = grid_search.best_estimator_

    model_path = f"models/{target}_model.pkl"
    joblib.dump(best_model, model_path)

    results.append({
        "target": target,
        "best_parameters": str(grid_search.best_params_),
        "best_cv_roc_auc": grid_search.best_score_
    })

    print("Best parameters:", grid_search.best_params_)
    print("Best CV ROC-AUC:", round(grid_search.best_score_, 4))
    print("Model saved:", model_path)

results_df = pd.DataFrame(results)

results_df.to_csv(
    "reports/model_training_results.csv",
    index=False
)

print("\nALL SIX MODELS TRAINED SUCCESSFULLY!")
print("\nTraining Summary:")
print(results_df.to_string(index=False))

