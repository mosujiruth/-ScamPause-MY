
from pathlib import Path
import joblib


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

MODEL1_PATH = (
    BASE_DIR / "models" / "message_classifier.joblib"
)

MODEL2_PATH = (
    BASE_DIR / "models" / "social_engineering_model_v2.joblib"
)


# ==========================================
# 2. SOCIAL ENGINEERING LABELS
# ==========================================

TACTIC_LABELS = [
    "urgency",
    "fear",
    "authority",
    "secrecy",
    "financial_pressure",
    "credential_request",
    "unrealistic_reward"
]

TACTIC_THRESHOLD = 0.50


# ==========================================
# 3. LOAD TRAINED MODELS
# ==========================================

def load_models():

    if not MODEL1_PATH.exists():
        raise FileNotFoundError(
            f"Model 1 not found: {MODEL1_PATH}"
        )

    if not MODEL2_PATH.exists():
        raise FileNotFoundError(
            f"Model 2 V2 not found: {MODEL2_PATH}"
        )

    model1 = joblib.load(MODEL1_PATH)
    model2 = joblib.load(MODEL2_PATH)

    print("MODEL 1 LOADED SUCCESSFULLY!")
    print("MODEL 2 V2 LOADED SUCCESSFULLY!")

    return model1, model2


# Load models once when this module is imported.
MODEL1, MODEL2 = load_models()


# ==========================================
# 4. VALIDATE MODEL STRUCTURE
# ==========================================

if list(MODEL2.classes_) != list(range(len(TACTIC_LABELS))):
    raise ValueError(
        "Model 2 class mapping does not match TACTIC_LABELS!"
    )

if not hasattr(MODEL1, "predict_proba"):
    raise TypeError("Model 1 must support predict_proba.")

if not hasattr(MODEL2, "predict_proba"):
    raise TypeError("Model 2 must support predict_proba.")


# ==========================================
# 5. ANALYSE MESSAGE USING BOTH MODELS
# ==========================================

def analyze_message(message):

    if not isinstance(message, str):
        raise TypeError("Message must be a string.")

    message = message.strip()

    if not message:
        raise ValueError("Message cannot be empty.")

    # --------------------------------------
    # MODEL 1: SMS SPAM CLASSIFICATION
    # --------------------------------------

    prediction1 = MODEL1.predict([message])[0]

    probabilities1 = MODEL1.predict_proba([message])[0]

    class_scores = {
        str(label): float(score)
        for label, score in zip(
            MODEL1.classes_,
            probabilities1
        )
    }

    suspicious_score = class_scores[
        "spam_or_suspicious_like"
    ]

    legitimate_score = class_scores[
        "legitimate_like"
    ]

    # --------------------------------------
    # MODEL 2: SOCIAL ENGINEERING DETECTION
    # --------------------------------------

    probabilities2 = MODEL2.predict_proba([message])[0]

    tactic_results = {}

    detected_tactics = []

    for class_index, score in zip(
        MODEL2.classes_,
        probabilities2
    ):

        tactic = TACTIC_LABELS[int(class_index)]

        score = float(score)

        detected = score >= TACTIC_THRESHOLD

        tactic_results[tactic] = {
            "score": round(score, 4),
            "detected": detected
        }

        if detected:
            detected_tactics.append(tactic)

    # --------------------------------------
    # COMBINED ML OUTPUT
    # --------------------------------------

    results = {

        "message_classification": {

            "predicted_label": str(prediction1),

            "legitimate_score": round(
                legitimate_score, 4
            ),

            "suspicious_score": round(
                suspicious_score, 4
            ),

            "is_suspicious_like": (
                str(prediction1)
                == "spam_or_suspicious_like"
            )
        },

        "social_engineering": {

            "detected_tactics": detected_tactics,

            "tactic_scores": tactic_results,

            "threshold": TACTIC_THRESHOLD
        }

    }

    return results


# ==========================================
# 6. BASIC MANUAL TEST
# ==========================================

if __name__ == "__main__":

    test_messages = [

        "Congratulations! You won RM10000. "
        "Pay RM50 to claim your reward.",

        "Your bank account will be blocked. "
        "Send your OTP immediately.",

        "Hey, are we meeting for lunch tomorrow?",

        "Jangan kongsi kod OTP dengan sesiapa. "
        "Hubungi bank melalui nombor rasmi."

    ]

    print("\nSCAMPAUSE MY - HYBRID ML TEST")
    print("=" * 60)

    for message in test_messages:

        print("\nMESSAGE:")
        print(message)

        result = analyze_message(message)

        print("\nMODEL 1:")
        print(result["message_classification"])

        print("\nMODEL 2:")
        print(
            result["social_engineering"]
            ["detected_tactics"]
        )

        print("\nTACTIC SCORES:")

        for tactic, details in (
            result["social_engineering"]
            ["tactic_scores"].items()
        ):

            print(
                f"{tactic:25} "
                f"{details['score']:.4f} "
                f"{details['detected']}"
            )

        print("-" * 60)

    print("\nHYBRID ML TEST COMPLETED!")
