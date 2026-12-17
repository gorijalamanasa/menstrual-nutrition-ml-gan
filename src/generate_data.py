
import pandas as pd
from pathlib import Path
from ctgan import CTGAN

# 1. Load the seed dataset
input_path = Path("data/raw/menstrual_seed_dataset.csv")
df = pd.read_csv(input_path)

print("Seed dataset loaded:", df.shape)

# 2. Identify categorical columns
categorical_columns = [
    "cycle_phase",
    "activity_level"
]

# 3. Create and train CTGAN
print("Starting CTGAN training...")

ctgan = CTGAN(
    epochs=300,
    batch_size=500,
    verbose=True
)

ctgan.fit(
    df,
    discrete_columns=categorical_columns
)

print("CTGAN training completed!")

# 4. Generate synthetic records
print("Generating 100,000 synthetic records...")

synthetic_data = ctgan.sample(100000)

# 5. Save synthetic dataset
output_path = Path("data/synthetic/menstrual_synthetic_dataset.csv")
output_path.parent.mkdir(parents=True, exist_ok=True)

synthetic_data.to_csv(output_path, index=False)

print("Synthetic dataset generated successfully!")
print("Synthetic dataset shape:", synthetic_data.shape)
print("Saved at:", output_path)
