
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = (
    BASE_DIR / "data" / "annotated" /
    "social_engineering_500_reviewed.csv"
)

LABELS = [
    "urgency",
    "fear",
    "authority",
    "secrecy",
    "financial_pressure",
    "credential_request",
    "unrealistic_reward"
]

print("Loading Social Engineering Dataset...")

df = pd.read_csv(DATA_PATH)

# Check required columns
required = ["text", "language", "source"] + LABELS

missing = set(required) - set(df.columns)

if missing:
    raise ValueError(f"Missing columns: {missing}")

# Check empty messages
if df["text"].isna().any() or df["text"].astype(str).str.strip().eq("").any():
    raise ValueError("Empty messages detected!")

# Check binary labels
for label in LABELS:
    if df[label].isna().any():
        raise ValueError(f"Missing values in {label}")

    if not df[label].isin([0, 1]).all():
        raise ValueError(f"Invalid values in {label}")

# Check duplicate messages
duplicates = df["text"].str.lower().duplicated().sum()

print("\nDATASET VALIDATION RESULTS")
print("--------------------------")

print("Total messages:", len(df))

print("\nLanguage distribution:")
print(df["language"].value_counts())

print("\nPositive examples per tactic:")

for label in LABELS:
    positive = int(df[label].sum())
    negative = int((df[label] == 0).sum())

    print(f"{label}: {positive} positive, {negative} negative")

print("\nDuplicate messages:", duplicates)

print("\nDATASET VALIDATION PASSED!")
