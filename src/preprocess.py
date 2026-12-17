
import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from scipy.stats import ks_2samp, chi2_contingency

from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

# -------------------------------------------------
# 1. PROJECT CONFIGURATION
# -------------------------------------------------

RANDOM_STATE = 42

NUMERICAL_COLUMNS = [
    "age", "bmi", "sleep_hours", "stress_level",
    "water_intake", "flow_intensity", "fatigue",
    "cramps", "headache", "bloating", "acne",
    "sugar_cravings", "symptom_score"
]

CATEGORICAL_COLUMNS = [
    "cycle_phase", "activity_level"
]

TARGET_COLUMNS = [
    "iron", "magnesium", "hydration",
    "anti_inflammatory", "reduced_sugar",
    "hormone_support"
]

FEATURE_COLUMNS = NUMERICAL_COLUMNS + CATEGORICAL_COLUMNS

# -------------------------------------------------
# 2. LOAD DATASETS
# -------------------------------------------------

print("\nLoading datasets...")

seed_df = pd.read_csv(
    "data/raw/menstrual_seed_dataset.csv"
)

df = pd.read_csv(
    "data/synthetic/menstrual_synthetic_dataset.csv"
)

print("Seed dataset:", seed_df.shape)
print("Synthetic dataset:", df.shape)

# -------------------------------------------------
# 3. DATA QUALITY CHECKS
# -------------------------------------------------

print("\nChecking data quality...")

if df.isnull().sum().sum() > 0:
    raise ValueError("Missing values detected!")

if df.duplicated().sum() > 0:
    raise ValueError("Duplicate rows detected!")

if not set(TARGET_COLUMNS).issubset(df.columns):
    raise ValueError("Target columns are missing!")

if not set(FEATURE_COLUMNS).issubset(df.columns):
    raise ValueError("Feature columns are missing!")

for col in TARGET_COLUMNS:
    if not set(df[col].unique()).issubset({0, 1}):
        raise ValueError(f"Invalid target values in {col}")

print("Data quality checks passed!")

# -------------------------------------------------
# 4. KS TEST - NUMERICAL DISTRIBUTIONS
# -------------------------------------------------

print("\nKS TEST RESULTS")

ks_results = []

for col in NUMERICAL_COLUMNS:

    result = ks_2samp(
        seed_df[col],
        df[col]
    )

    ks_results.append({
        "feature": col,
        "statistic": result.statistic,
        "p_value": result.pvalue
    })

ks_df = pd.DataFrame(ks_results)

print(ks_df.to_string(index=False))

# -------------------------------------------------
# 5. CHI-SQUARE TEST - CATEGORICAL DISTRIBUTIONS
# -------------------------------------------------

print("\nCHI-SQUARE TEST RESULTS")

chi_results = []

for col in CATEGORICAL_COLUMNS:

    categories = sorted(
        set(seed_df[col].unique()) |
        set(df[col].unique())
    )

    seed_counts = (
        seed_df[col]
        .value_counts()
        .reindex(categories, fill_value=0)
    )

    synthetic_counts = (
        df[col]
        .value_counts()
        .reindex(categories, fill_value=0)
    )

    contingency_table = pd.DataFrame({
        "seed": seed_counts,
        "synthetic": synthetic_counts
    })

    chi2, p_value, dof, expected = (
        chi2_contingency(contingency_table)
    )

    chi_results.append({
        "feature": col,
        "chi2": chi2,
        "p_value": p_value
    })

chi_df = pd.DataFrame(chi_results)

print(chi_df.to_string(index=False))

# -------------------------------------------------
# 6. SEPARATE FEATURES AND TARGETS
# -------------------------------------------------

X = df[FEATURE_COLUMNS].copy()
y = df[TARGET_COLUMNS].copy()

# -------------------------------------------------
# 7. TRAIN-TEST SPLIT
# -------------------------------------------------

print("\nSplitting dataset...")

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=RANDOM_STATE
)

# -------------------------------------------------
# 8. PREPROCESSING PIPELINE
# -------------------------------------------------

numerical_pipeline = Pipeline([
    ("scaler", StandardScaler())
])

categorical_pipeline = Pipeline([
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])

preprocessor = ColumnTransformer([
    ("numerical", numerical_pipeline, NUMERICAL_COLUMNS),
    ("categorical", categorical_pipeline, CATEGORICAL_COLUMNS)
])

# Fit only on training data
X_train_processed = preprocessor.fit_transform(X_train)

# Transform test data without fitting again
X_test_processed = preprocessor.transform(X_test)

# -------------------------------------------------
# 9. SAVE PROCESSED DATA AND PREPROCESSOR
# -------------------------------------------------

Path("data/processed").mkdir(
    parents=True,
    exist_ok=True
)

Path("models").mkdir(
    parents=True,
    exist_ok=True
)

joblib.dump(
    preprocessor,
    "models/preprocessor.pkl"
)

joblib.dump(
    FEATURE_COLUMNS,
    "models/feature_columns.pkl"
)

pd.DataFrame(
    X_train_processed,
    columns=preprocessor.get_feature_names_out()
).to_csv(
    "data/processed/X_train.csv",
    index=False
)

pd.DataFrame(
    X_test_processed,
    columns=preprocessor.get_feature_names_out()
).to_csv(
    "data/processed/X_test.csv",
    index=False
)

y_train.to_csv(
    "data/processed/y_train.csv",
    index=False
)

y_test.to_csv(
    "data/processed/y_test.csv",
    index=False
)

ks_df.to_csv(
    "reports/ks_test_results.csv",
    index=False
)

chi_df.to_csv(
    "reports/chi_square_results.csv",
    index=False
)

# -------------------------------------------------
# 10. FINAL SUMMARY
# -------------------------------------------------

print("\nPREPROCESSING COMPLETED SUCCESSFULLY!")

print("Training features:", X_train_processed.shape)
print("Testing features:", X_test_processed.shape)

print("Training targets:", y_train.shape)
print("Testing targets:", y_test.shape)

print("\nSaved preprocessor: models/preprocessor.pkl")
print("Saved processed datasets: data/processed/")
print("Saved statistical reports: reports/")

