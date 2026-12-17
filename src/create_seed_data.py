
import numpy as np
import pandas as pd
from pathlib import Path

np.random.seed(42)

N = 5000

df = pd.DataFrame({
    "age": np.random.randint(18, 46, N),
    "bmi": np.round(np.random.uniform(17, 35, N), 1),
    "sleep_hours": np.round(np.random.uniform(4, 10, N), 1),
    "stress_level": np.random.randint(1, 6, N),
    "water_intake": np.round(np.random.uniform(0.5, 4, N), 1),
    "cycle_phase": np.random.choice(
        ["menstrual", "follicular", "ovulatory", "luteal"], N
    ),
    "activity_level": np.random.choice(
        ["low", "moderate", "high"], N
    ),
    "flow_intensity": np.random.randint(1, 6, N),
    "fatigue": np.random.randint(1, 6, N),
    "cramps": np.random.randint(1, 6, N),
    "headache": np.random.randint(1, 6, N),
    "bloating": np.random.randint(1, 6, N),
    "acne": np.random.randint(1, 6, N),
    "sugar_cravings": np.random.randint(1, 6, N),
    "symptom_score": np.random.randint(0, 26, N)
})

df["iron"] = (
    (df["flow_intensity"] >= 4) | (df["fatigue"] >= 4)
).astype(int)

df["magnesium"] = (
    (df["cramps"] >= 3) | (df["headache"] >= 3)
).astype(int)

df["hydration"] = (df["water_intake"] < 2).astype(int)

df["anti_inflammatory"] = (
    (df["cramps"] >= 3) | (df["bloating"] >= 3)
).astype(int)

df["reduced_sugar"] = (df["sugar_cravings"] >= 3).astype(int)

df["hormone_support"] = (
    (df["cycle_phase"] == "luteal") |
    (df["acne"] >= 3)
).astype(int)

output_path = Path("data/raw/menstrual_seed_dataset.csv")
output_path.parent.mkdir(parents=True, exist_ok=True)

df.to_csv(output_path, index=False)

print("Seed dataset created successfully!")
print("Dataset shape:", df.shape)
print("Saved at:", output_path)
print(df.head())
