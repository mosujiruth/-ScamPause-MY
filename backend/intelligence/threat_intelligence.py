
from intelligence.ml_engine import analyze_message
from intelligence.ml_engine import TACTIC_LABELS

from intelligence.rule_engine import detect_rules


# ==========================================
# 1. COMBINE ML AND RULE-BASED DETECTION
# ==========================================

def analyze_threat(message):

    if not isinstance(message, str):
        raise TypeError("Message must be a string.")

    message = message.strip()

    if not message:
        raise ValueError("Message cannot be empty.")

    # --------------------------------------
    # MODEL ANALYSIS
    # --------------------------------------

    ml_result = analyze_message(message)

    # --------------------------------------
    # RULE-BASED ANALYSIS
    # --------------------------------------

    rule_result = detect_rules(message)

    ml_tactics = (
        ml_result["social_engineering"]["detected_tactics"]
    )

    rule_tactics = rule_result["detected_tactics"]

    ml_scores = (
        ml_result["social_engineering"]["tactic_scores"]
    )

    # --------------------------------------
    # COMBINE TACTIC RESULTS
    # --------------------------------------

    combined_tactics = []

    tactic_details = {}

    for tactic in TACTIC_LABELS:

        ml_detected = tactic in ml_tactics

        rule_detected = tactic in rule_tactics

        detected = ml_detected or rule_detected

        sources = []

        if ml_detected:
            sources.append("ml_model")

        if rule_detected:
            sources.append("rule_engine")

        tactic_details[tactic] = {

            "detected": detected,

            "ml_detected": ml_detected,

            "rule_detected": rule_detected,

            "ml_score": ml_scores[tactic]["score"],

            "sources": sources

        }

        if detected:
            combined_tactics.append(tactic)

    # --------------------------------------
    # FINAL COMBINED OUTPUT
    # --------------------------------------

    result = {

        "message_classification": (
            ml_result["message_classification"]
        ),

        "social_engineering": {

            "detected_tactics": combined_tactics,

            "ml_detected_tactics": ml_tactics,

            "rule_detected_tactics": rule_tactics,

            "tactic_details": tactic_details

        },

        "rule_analysis": {

            "evidence": rule_result["evidence"],

            "rule_count": rule_result["rule_count"]

        },

        "engine_information": {

            "model_1": "SMS Spam Classifier",

            "model_2": "Social Engineering Model V2",

            "rule_engine": "Pattern-Based Detection",

            "hybrid_engine": "ScamPause MY Hybrid Intelligence"

        }

    }

    return result


# ==========================================
# 2. MANUAL HYBRID TESTING
# ==========================================

if __name__ == "__main__":

    test_messages = [

        "Your bank account will be blocked within "
        "10 minutes. Send your OTP immediately.",

        "This is the immigration enforcement unit. "
        "Pay RM450 today to avoid legal action.",

        "Keep this offer confidential from your family. "
        "Transfer RM200 to reserve your place.",

        "Congratulations! You have been selected for "
        "a free luxury motorcycle.",

        "Jangan kongsi kod OTP dengan sesiapa. "
        "Hubungi bank melalui nombor rasmi di belakang kad.",

        "Hey, are we meeting for lunch tomorrow?"

    ]

    print("\nSCAMPAUSE MY - HYBRID INTELLIGENCE TEST")

    print("=" * 70)

    for message in test_messages:

        print("\nMESSAGE:")
        print(message)

        result = analyze_threat(message)

        print("\nMODEL 1 CLASSIFICATION:")

        print(
            result["message_classification"]
            ["predicted_label"]
        )

        print("\nCOMBINED DETECTED TACTICS:")

        tactics = (
            result["social_engineering"]
            ["detected_tactics"]
        )

        print(tactics if tactics else "None")

        print("\nTACTIC SOURCES:")

        for tactic, details in (
            result["social_engineering"]
            ["tactic_details"].items()
        ):

            if details["detected"]:

                print(
                    f"{tactic:25} | "
                    f"ML: {details['ml_detected']} | "
                    f"RULE: {details['rule_detected']} | "
                    f"SCORE: {details['ml_score']:.4f}"
                )

        print("\nRULE EVIDENCE:")

        for item in result["rule_analysis"]["evidence"]:

            print(
                f"[{item['tactic']}] "
                f"{item['matched_text']}"
            )

        print("-" * 70)

    print("\nHYBRID INTELLIGENCE TEST COMPLETED!")
