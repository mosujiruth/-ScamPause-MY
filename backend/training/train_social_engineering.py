
from pathlib import Path
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.multiclass import OneVsRestClassifier
from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    classification_report,
    f1_score,
    hamming_loss,
    accuracy_score
)

# ==================================
# 1. PROJECT PATHS
# ==================================

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = (
    BASE_DIR / "data" / "annotated" /
    "social_engineering_518.csv"
)

MODEL_DIR = BASE_DIR / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

MODEL_PATH = MODEL_DIR / "social_engineering_model_v2.joblib"

# ==================================
# 2. TACTIC LABELS
# ==================================

LABELS = [
    "urgency",
    "fear",
    "authority",
    "secrecy",
    "financial_pressure",
    "credential_request",
    "unrealistic_reward"
]

# ==================================
# 3. LOAD DATASET
# ==================================

print("Loading Social Engineering Dataset...")

df = pd.read_csv(DATA_PATH)

if df.empty:
    raise ValueError("Dataset is empty!")

if df["text"].isna().any():
    raise ValueError("Missing message text detected!")

if not df[LABELS].isin([0, 1]).all().all():
    raise ValueError("Invalid tactic labels detected!")

X = df["text"].astype(str)
y = df[LABELS].astype(int)

print("Total messages:", len(df))

# ==================================
# 4. SPLIT DATASET
# ==================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42
)

print("\nTRAINING INFORMATION")
print("--------------------")

print("Training messages:", len(X_train))
print("Testing messages:", len(X_test))

print("\nPositive training examples:")
print(y_train.sum())

print("\nPositive testing examples:")
print(y_test.sum())

# ==================================
# 5. BUILD ML PIPELINE
# ==================================

model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            ngram_range=(1, 2),
            min_df=2,
            max_features=30000,
            sublinear_tf=True
        )
    ),
    (
        "classifier",
        OneVsRestClassifier(
            LogisticRegression(
                max_iter=2000,
                class_weight="balanced",
                solver="liblinear",
                random_state=42
            )
        )
    )
])

# ==================================
# 6. TRAIN MODEL
# ==================================

print("\nTraining ScamPause MY Model 2...")

model.fit(X_train, y_train)

print("Training completed!")

# ==================================
# 7. PREDICTION
# ==================================

predictions = model.predict(X_test)

# ==================================
# 8. MODEL EVALUATION
# ==================================

print("\nCLASSIFICATION REPORT")
print("---------------------")

print(
    classification_report(
        y_test,
        predictions,
        target_names=LABELS,
        zero_division=0
    )
)

print("\nOVERALL PERFORMANCE")
print("-------------------")

print(
    "Micro F1:",
    round(f1_score(y_test, predictions, average="micro"), 4)
)

print(
    "Macro F1:",
    round(f1_score(y_test, predictions, average="macro"), 4)
)

print(
    "Hamming Loss:",
    round(hamming_loss(y_test, predictions), 4)
)

print(
    "Exact Match Accuracy:",
    round(accuracy_score(y_test, predictions), 4)
)

# ==================================
# 9. SAVE MODEL
# ==================================

joblib.dump(model, MODEL_PATH)

print("\nMODEL 2 TRAINING COMPLETED!")
print("Saved model:", MODEL_PATH)
