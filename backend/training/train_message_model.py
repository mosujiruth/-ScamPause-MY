
from pathlib import Path
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.metrics import confusion_matrix

# Locate backend directory
BASE_DIR = Path(__file__).resolve().parents[1]

# Dataset and model locations
DATA_PATH = BASE_DIR / "data" / "processed" / "message_classifier.csv"
MODEL_DIR = BASE_DIR / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

# Load dataset
df = pd.read_csv(DATA_PATH)

X = df["text"]
y = df["label"]

# Split dataset: 80% training, 20% testing
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("Training messages:", len(X_train))
print("Testing messages:", len(X_test))

# Create ML pipeline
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
        LogisticRegression(
            max_iter=1000,
            class_weight="balanced",
            random_state=42
        )
    )
])

# Train model
print("\nTraining ScamPause MY Model 1...")

model.fit(X_train, y_train)

# Test model
predictions = model.predict(X_test)

# Evaluate performance
print("\nCLASSIFICATION REPORT")

print(classification_report(
    y_test,
    predictions,
    labels=[
        "legitimate_like",
        "spam_or_suspicious_like"
    ],
    zero_division=0
))

print("\nCONFUSION MATRIX")

print(confusion_matrix(
    y_test,
    predictions,
    labels=[
        "legitimate_like",
        "spam_or_suspicious_like"
    ]
))

# Save trained model
joblib.dump(
    model,
    MODEL_DIR / "message_classifier.joblib"
)

print("\nMODEL TRAINING COMPLETED!")
print("Model saved successfully.")
