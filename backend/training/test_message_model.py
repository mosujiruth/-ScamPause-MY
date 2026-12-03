
from pathlib import Path
import joblib

BASE_DIR = Path(__file__).resolve().parents[1]

MODEL_PATH = BASE_DIR / "models" / "message_classifier.joblib"

# Load trained model
model = joblib.load(MODEL_PATH)

# New messages for testing
test_messages = [
    "Congratulations! You won a free prize. Claim now!",
    "Your bank account is blocked. Send your OTP immediately.",
    "Hey, are we meeting for lunch tomorrow?",
    "Please submit your assignment before Friday.",
    "You have won RM10000. Pay RM50 to claim your reward."
]

# Get model classes
classes = model.named_steps["classifier"].classes_

for message in test_messages:

    prediction = model.predict([message])[0]

    probabilities = model.predict_proba([message])[0]

    scores = dict(zip(classes, probabilities))

    suspicious_score = scores.get(
        "spam_or_suspicious_like", 0
    )

    print("\nMessage:", message)

    print("Prediction:", prediction)

    print(
        "Suspicious-like model score:",
        round(float(suspicious_score), 3)
    )

    print("-" * 60)
