
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data" / "annotated"

MAIN_FILE = DATA_DIR / "social_engineering_500_reviewed.csv"
EXTRA_FILE = DATA_DIR / "model2_targeted_examples.csv"

OUTPUT_FILE = DATA_DIR / "social_engineering_518.csv"

LABELS = [
    "urgency",
    "fear",
    "authority",
    "secrecy",
    "financial_pressure",
    "credential_request",
    "unrealistic_reward"
]

COLUMNS = ["text", "language", "source"] + LABELS

print("Loading Model 2 datasets...")

main_df = pd.read_csv(MAIN_FILE)
extra_df = pd.read_csv(EXTRA_FILE)

# Keep only the columns required for Model 2
main_df = main_df[COLUMNS]
extra_df = extra_df[COLUMNS]

# Combine datasets
combined = pd.concat(
    [main_df, extra_df],
    ignore_index=True
)

# Clean text for duplicate checking
combined["text"] = combined["text"].astype(str).str.strip()

combined["_check"] = (
    combined["text"]
    .str.lower()
    .str.replace(r"\s+", " ", regex=True)
)

before = len(combined)

# Remove duplicate messages
combined = combined.drop_duplicates(
    subset="_check",
    keep="first"
)

combined = combined.drop(columns="_check")

# Validate labels
for label in LABELS:
    combined[label] = pd.to_numeric(
        combined[label], errors="raise"
    )

    if not combined[label].isin([0, 1]).all():
        raise ValueError(f"Invalid labels: {label}")

# Save merged dataset
combined.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

print("\nMERGING COMPLETED!")
print("-------------------")
print("Original messages:", len(main_df))
print("Additional messages:", len(extra_df))
print("Duplicates removed:", before - len(combined))
print("Final messages:", len(combined))

print("\nLanguage distribution:")
print(combined["language"].value_counts())

print("\nSaved to:", OUTPUT_FILE)
