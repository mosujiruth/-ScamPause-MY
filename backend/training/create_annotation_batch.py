
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]

SOURCE = BASE_DIR / "data" / "processed" / "message_classifier.csv"

OUTPUT = BASE_DIR / "data" / "annotated" / "uci_tactic_batch1.csv"

LABELS = [
    "urgency",
    "fear",
    "authority",
    "secrecy",
    "financial_pressure",
    "credential_request",
    "unrealistic_reward"
]

df = pd.read_csv(SOURCE)

# Select 30 suspicious and 20 legitimate messages
suspicious = df[
    df["label"] == "spam_or_suspicious_like"
].sample(n=30, random_state=42)

legitimate = df[
    df["label"] == "legitimate_like"
].sample(n=20, random_state=42)

# Combine and shuffle
batch = pd.concat(
    [suspicious, legitimate]
).sample(frac=1, random_state=42).reset_index(drop=True)

# Preserve original classification for reference
batch = batch.rename(
    columns={"label": "original_message_label"}
)

# Add empty annotation columns
for label in LABELS:
    batch[label] = ""

# Export annotation batch
batch = batch[
    ["text", "language", "source", "original_message_label"] + LABELS
]

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

batch.to_csv(OUTPUT, index=False, encoding="utf-8")

print("ANNOTATION BATCH CREATED!")
print("Total messages:", len(batch))
print("Saved to:", OUTPUT)
