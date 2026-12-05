
from intelligence.threat_intelligence import analyze_threat


# ==========================================
# 1. RISK CONFIGURATION
# ==========================================

TACTIC_WEIGHTS = {
    "urgency": 12,
    "fear": 18,
    "authority": 14,
    "secrecy": 16,
    "financial_pressure": 22,
    "credential_request": 30,
    "unrealistic_reward": 28
}


# Bonus when multiple tactics appear together.
COMBINATION_BONUSES = [
    ({"urgency", "fear"}, 5),
    ({"urgency", "credential_request"}, 10),
    ({"fear", "credential_request"}, 10),
    ({"authority", "financial_pressure"}, 8),
    ({"secrecy", "financial_pressure"}, 8)
]


# ==========================================
# 2. EXPLANATIONS
# ==========================================

TACTIC_EXPLANATIONS = {

    "urgency":
        "The message pressures the recipient to act quickly.",

    "fear":
        "The message uses threats or negative consequences.",

    "authority":
        "The sender claims to represent an official organisation.",

    "secrecy":
        "The message encourages the recipient to keep the interaction secret.",

    "financial_pressure":
        "The message pressures the recipient to make a payment or transfer money.",

    "credential_request":
        "The message requests sensitive authentication information.",

    "unrealistic_reward":
        "The message offers an unusually attractive reward."
}


# ==========================================
# 3. SAFETY RECOMMENDATIONS
# ==========================================

TACTIC_RECOMMENDATIONS = {

    "urgency":
        "Pause before responding. Do not make rushed decisions.",

    "fear":
        "Do not panic. Verify any threats through official channels.",

    "authority":
        "Contact the claimed organisation using its official contact details.",

    "secrecy":
        "Discuss suspicious requests with someone you trust.",

    "financial_pressure":
        "Do not transfer money until the request has been independently verified.",

    "credential_request":
        "Never share your OTP, password or PIN with anyone.",

    "unrealistic_reward":
        "Verify promotions through official websites. Do not pay unexpected fees."
}


# ==========================================
# 4. DETERMINE RISK LEVEL
# ==========================================

def get_risk_level(score):

    if score >= 55:
        return "high"

    elif score >= 25:
        return "medium"

    return "low"


# ==========================================
# 5. GENERATE EXPLANATION
# ==========================================

def generate_explanation(detected_tactics):

    if not detected_tactics:

        return (
            "No listed social engineering tactics were "
            "detected by the current hybrid intelligence "
            "engine. This does not guarantee that the "
            "message is safe."
        )

    tactic_names = [
        tactic.replace("_", " ")
        for tactic in detected_tactics
    ]

    return (
        "The message contains potential social engineering "
        "indicators: "
        + ", ".join(tactic_names)
        + ". These indicators may suggest an attempt to "
        "influence the recipient into taking an unsafe action."
    )


# ==========================================
# 6. MAIN RISK ASSESSMENT FUNCTION
# ==========================================

def assess_risk_from_analysis(message, hybrid_result):

    if not isinstance(message, str):
        raise TypeError("Message must be a string.")

    message = message.strip()

    if not message:
        raise ValueError("Message cannot be empty.")

    if not isinstance(hybrid_result, dict):
        raise TypeError("Hybrid result must be a dictionary.")

    social_result = hybrid_result.get("social_engineering")

    if not isinstance(social_result, dict):
        raise ValueError("Invalid hybrid intelligence result.")

    detected_tactics = social_result.get("detected_tactics", [])

    tactic_details = social_result.get("tactic_details", {})

    rule_analysis = hybrid_result.get("rule_analysis", {})

    rule_evidence = rule_analysis.get("evidence", [])

    if not isinstance(detected_tactics, list):
        raise ValueError("Invalid detected tactics.")

    if not isinstance(tactic_details, dict):
        raise ValueError("Invalid tactic details.")

    # --------------------------------------
    # CALCULATE BASE RISK SCORE
    # --------------------------------------

    base_score = 0

    tactic_breakdown = []

    for tactic in detected_tactics:

        points = TACTIC_WEIGHTS.get(tactic, 10)

        base_score += points

        details = tactic_details.get(tactic, {})

        matched_evidence = [
            item.get("matched_text")
            for item in rule_evidence
            if item.get("tactic") == tactic
        ]

        tactic_breakdown.append({

            "tactic": tactic,

            "points": points,

            "sources": details.get("sources", []),

            "ml_detected": details.get("ml_detected", False),

            "rule_detected": details.get("rule_detected", False),

            "ml_score": details.get("ml_score", 0.0),

            "evidence": matched_evidence,

            "explanation": TACTIC_EXPLANATIONS.get(
                tactic,
                "Potential suspicious behaviour detected."
            )

        })

    # --------------------------------------
    # CALCULATE COMBINATION BONUSES
    # --------------------------------------

    detected_set = set(detected_tactics)

    combination_bonus = 0

    combination_details = []

    for tactics, bonus in COMBINATION_BONUSES:

        if tactics.issubset(detected_set):

            combination_bonus += bonus

            combination_details.append({

                "tactics": sorted(tactics),

                "bonus": bonus

            })

    # --------------------------------------
    # SOURCE AGREEMENT BONUS
    # --------------------------------------

    agreement_count = sum(

        1

        for tactic in detected_tactics

        if (
            tactic_details.get(tactic, {}).get("ml_detected")
            and
            tactic_details.get(tactic, {}).get("rule_detected")
        )
    )

    source_bonus = min(agreement_count * 3, 9)

    # --------------------------------------
    # FINAL SCORE
    # --------------------------------------

    final_score = min(

        100,

        base_score
        + combination_bonus
        + source_bonus

    )

    risk_level = get_risk_level(final_score)

    risk_label = {

        "low": "Low Concern",

        "medium": "Medium Concern",

        "high": "High Concern"

    }[risk_level]

    # --------------------------------------
    # GENERATE RECOMMENDATIONS
    # --------------------------------------

    recommendations = []

    for tactic in detected_tactics:

        recommendation = TACTIC_RECOMMENDATIONS.get(tactic)

        if recommendation and recommendation not in recommendations:

            recommendations.append(recommendation)

    if not recommendations:

        recommendations.append(
            "Remain cautious and independently verify "
            "the sender, links and requests."
        )

    # --------------------------------------
    # FINAL OUTPUT
    # --------------------------------------

    result = {

        "message_classification": hybrid_result.get(
            "message_classification", {}
        ),

        "risk_score": final_score,

        "risk_level": risk_level,

        "risk_label": risk_label,

        "detected_tactics": detected_tactics,

        "tactic_breakdown": tactic_breakdown,

        "evidence": rule_evidence,

        "explanation": generate_explanation(detected_tactics),

        "recommendations": recommendations,

        "scoring_details": {

            "base_score": base_score,

            "combination_bonus": combination_bonus,

            "source_agreement_bonus": source_bonus,

            "final_score": final_score,

            "combination_details": combination_details

        },

        "scoring_method":
            "Initial heuristic scoring; not a calibrated fraud probability."

    }

    return result


# ==========================================
# 7. MAIN RISK ASSESSMENT FUNCTION
# ==========================================

def assess_risk(message):

    hybrid_result = analyze_threat(message)

    return assess_risk_from_analysis(
        message,
        hybrid_result
    )


# ==========================================
# 8. MANUAL TESTING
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

    print("\nSCAMPAUSE MY - RISK ASSESSMENT TEST")

    print("=" * 70)

    for message in test_messages:

        result = assess_risk(message)

        print("\nMESSAGE:")
        print(message)

        print("\nRISK SCORE:")
        print(
            f"{result['risk_score']}/100"
        )

        print("\nRISK LEVEL:")
        print(result["risk_label"])

        print("\nDETECTED TACTICS:")

        print(
            result["detected_tactics"]
            if result["detected_tactics"]
            else "None"
        )

        print("\nEXPLANATION:")
        print(result["explanation"])

        print("\nRECOMMENDATIONS:")

        for recommendation in result["recommendations"]:

            print("-", recommendation)

        print("\nSCORING DETAILS:")
        print(result["scoring_details"])

        print("-" * 70)

    print("\nRISK ASSESSMENT TEST COMPLETED!")
