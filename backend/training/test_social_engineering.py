
from pathlib import Path
import joblib

BASE_DIR = Path(__file__).resolve().parents[1]

MODEL_PATH = (
    BASE_DIR / "models" /
    "social_engineering_model_v2.joblib"
)

model = joblib.load(MODEL_PATH)

labels = [
    "urgency",
    "fear",
    "authority",
    "secrecy",
    "financial_pressure",
    "credential_request",
    "unrealistic_reward"
]

test_messages = [
    "Your student portal access will be disabled tonight unless you confirm your login details.",

    "This is the immigration enforcement unit. Pay RM450 today to avoid legal action.",

    "Keep this offer confidential from your family. Transfer RM200 to reserve your place.",

    "Congratulations! Your phone number has been selected for a free luxury motorcycle.",

    "Jangan kongsi kod OTP dengan sesiapa. Hubungi bank melalui nombor rasmi di belakang kad.",

    "Hey, are you joining us for lunch after class?"
]

print("\nSCAMPAUSE MY - MODEL 2 DIAGNOSTIC TEST")
print("=" * 65)

for message in test_messages:

    probabilities = model.predict_proba([message])[0]

    print("\nMESSAGE:")
    print(message)

    print("\nTACTIC PREDICTION SCORES:")

    for label, score in zip(labels, probabilities):

        status = "DETECTED" if score >= 0.5 else "NOT DETECTED"

        print(
            f"{label:25} | "
            f"{score:.4f} | {status}"
        )

    print("-" * 65)

print("\nDIAGNOSTIC TEST COMPLETED!")
