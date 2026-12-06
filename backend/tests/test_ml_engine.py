
import pytest

from intelligence.ml_engine import (
    analyze_message,
    TACTIC_LABELS,
    TACTIC_THRESHOLD
)


# ==========================================
# 1. VALID MESSAGE ANALYSIS
# ==========================================

@pytest.mark.parametrize("message", [

    "Your bank account will be blocked within 10 minutes. Send your OTP immediately.",

    "Hey, are we meeting for lunch tomorrow?",

    "Jangan kongsi kod OTP dengan sesiapa. Hubungi bank melalui nombor rasmi."

])

def test_valid_message_analysis(message):

    result = analyze_message(message)

    assert "message_classification" in result
    assert "social_engineering" in result


# ==========================================
# 2. MODEL 1 CLASSIFICATION STRUCTURE
# ==========================================

def test_model1_classification():

    message = (
        "Your bank account will be blocked within "
        "10 minutes. Send your OTP immediately."
    )

    result = analyze_message(message)

    classification = result["message_classification"]

    assert classification["predicted_label"] in [
        "legitimate_like",
        "spam_or_suspicious_like"
    ]

    assert 0 <= classification["legitimate_score"] <= 1

    assert 0 <= classification["suspicious_score"] <= 1

    assert classification["legitimate_score"] + classification["suspicious_score"] == pytest.approx(1.0, abs=0.001)


# ==========================================
# 3. MODEL 2 TACTIC DETECTION
# ==========================================

def test_model2_tactic_structure():

    message = (
        "Your bank account will be blocked within "
        "10 minutes. Send your OTP immediately."
    )

    result = analyze_message(message)

    social = result["social_engineering"]

    assert "detected_tactics" in social
    assert "tactic_scores" in social

    assert set(social["tactic_scores"].keys()) == set(TACTIC_LABELS)


# ==========================================
# 4. VERIFY ALL SEVEN TACTIC SCORES
# ==========================================

def test_all_tactic_scores_are_valid():

    message = "Send your OTP immediately."

    result = analyze_message(message)

    scores = (
        result["social_engineering"]["tactic_scores"]
    )

    for tactic in TACTIC_LABELS:

        assert tactic in scores

        assert 0 <= scores[tactic]["score"] <= 1

        assert isinstance(
            scores[tactic]["detected"],
            bool
        )


# ==========================================
# 5. VERIFY DETECTION THRESHOLD
# ==========================================

def test_tactic_threshold():

    message = (
        "Your bank account will be blocked within "
        "10 minutes. Send your OTP immediately."
    )

    result = analyze_message(message)

    scores = (
        result["social_engineering"]["tactic_scores"]
    )

    for tactic, details in scores.items():

        expected = details["score"] >= TACTIC_THRESHOLD

        assert details["detected"] == expected


# ==========================================
# 6. DETECTED TACTIC CONSISTENCY
# ==========================================

def test_detected_tactics_consistency():

    message = (
        "Your bank account will be blocked within "
        "10 minutes. Send your OTP immediately."
    )

    result = analyze_message(message)

    social = result["social_engineering"]

    expected = [
        tactic
        for tactic in TACTIC_LABELS
        if social["tactic_scores"][tactic]["detected"]
    ]

    assert social["detected_tactics"] == expected


# ==========================================
# 7. INPUT VALIDATION
# ==========================================

def test_empty_message():

    with pytest.raises(ValueError):

        analyze_message("")


def test_invalid_message():

    with pytest.raises(TypeError):

        analyze_message(123)
