
from pathlib import Path
import pandas as pd

# Locate backend folder
BASE_DIR = Path(__file__).resolve().parents[1]

# Dataset locations
UCI_PATH = BASE_DIR / "data" / "raw" / "SMSSpamCollection"

OUTPUT_PATH = (
    BASE_DIR / "data" / "processed" /
    "message_classifier.csv"
)

# Check whether dataset exists
if not UCI_PATH.exists():
    raise FileNotFoundError(
        f"Dataset not found: {UCI_PATH}"
    )

print("Loading UCI SMS dataset...")

# Read original dataset
df = pd.read_csv(
    UCI_PATH,
    sep="\t",
    header=None,
    names=["original_label", "text"],
    encoding="utf-8"
)

# Convert original labels
df["label"] = df["original_label"].map({
    "ham": "legitimate_like",
    "spam": "spam_or_suspicious_like"
})

# Add dataset information
df["language"] = "en"
df["source"] = "UCI_SMS"

# Keep required columns
df = df[
    ["text", "label", "language", "source"]
]

# Remove missing and empty messages
df = df.dropna(subset=["text", "label"])

df["text"] = df["text"].astype(str).str.strip()

df = df[df["text"] != ""]

# Remove duplicate messages
df = df.drop_duplicates(subset=["text"])

# Create output directory
OUTPUT_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)

# Export processed dataset
df.to_csv(
    OUTPUT_PATH,
    index=False,
    encoding="utf-8"
)

# Display results
print("\nDATASET PREPARATION COMPLETED!")

print("\nLabel distribution:")

print(df["label"].value_counts())

print("\nTotal messages:", len(df))

print("\nSample messages:")

print(df.head())

print("\nSaved to:", OUTPUT_PATH)
