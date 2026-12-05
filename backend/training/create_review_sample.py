
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]

DATA = BASE_DIR / "data" / "annotated" / "social_engineering_500_reviewed.csv"

OUTPUT = BASE_DIR / "data" / "annotated" / "social_engineering_review_sample.csv"

labels = [
    "urgency",
    "fear",
    "authority",
    "secrecy",
    "financial_pressure",
    "credential_request",
    "unrealistic_reward"
]

df = pd.read_csv(DATA)

selected = set()

# Select 5 positive and 5 negative examples per tactic
for label in labels:

    positive = df[df[label] == 1].sample(
        n=min(5, (df[label] == 1).sum()),
        random_state=42
    )

    negative = df[df[label] == 0].sample(
        n=min(5, (df[label] == 0).sum()),
        random_state=42
    )

    selected.update(positive.index)
    selected.update(negative.index)

review = df.loc[sorted(selected)].copy()

review.to_csv(OUTPUT, index=False, encoding="utf-8-sig")

print("REVIEW SAMPLE CREATED!")
print("Messages to inspect:", len(review))
print("Saved to:", OUTPUT)
