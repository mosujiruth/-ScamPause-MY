
import pytest

from intelligence.rule_engine import detect_rules


# ==========================================
# 1. TEST ALL SEVEN DETECTION TACTICS
# ==========================================

@pytest.mark.parametrize("message, expected_tactic", [

    (
        "Your account will expire within 10 minutes. Act now.",
        "urgency"
    ),

    (
        "Sila sahkan akaun anda sekarang.",
        "urgency"
    ),

    (
        "Your bank account will be blocked today.",
        "fear"
    ),

    (
        "This is the immigration enforcement unit.",
        "authority"
    ),

    (
        "Keep this offer confidential from your family.",
        "secrecy"
    ),

    (
        "Transfer RM200 to reserve your place.",
        "financial_pressure"
    ),

    (
        "Send your OTP immediately.",
        "credential_request"
    ),

    (
        "Congratulations! You have been selected for a free luxury motorcycle.",
        "unrealistic_reward"
    )

])

def test_detects_social_engineering_tactics(message, expected_tactic):

    result = detect_rules(message)

    assert expected_tactic in result["detected_tactics"]


# ==========================================
# 2. PROTECTIVE OTP MESSAGE
# ==========================================

def test_protective_otp_message():

    message = (
        "Jangan kongsi kod OTP dengan sesiapa. "
        "Hubungi bank melalui nombor rasmi di belakang kad."
    )

    result = detect_rules(message)

    assert "credential_request" not in result["detected_tactics"]


# ==========================================
# 3. NORMAL CONVERSATION
# ==========================================

def test_normal_conversation():

    message = "Hey, are we meeting for lunch tomorrow?"

    result = detect_rules(message)

    assert result["detected_tactics"] == []
    assert result["evidence"] == []


# ==========================================
# 4. MULTIPLE TACTICS
# ==========================================

def test_multiple_tactics():

    message = (
        "Your bank account will be blocked within "
        "10 minutes. Send your OTP immediately."
    )

    result = detect_rules(message)

    expected = {
        "urgency",
        "fear",
        "credential_request"
    }

    assert expected.issubset(set(result["detected_tactics"]))


# ==========================================
# 5. EVIDENCE STRUCTURE
# ==========================================

def test_evidence_structure():

    message = "Send your OTP immediately."

    result = detect_rules(message)

    assert len(result["evidence"]) > 0

    for item in result["evidence"]:

        assert "tactic" in item
        assert "matched_text" in item
        assert "context" in item
        assert "explanation" in item
        assert "source" in item

        assert item["source"] == "rule_engine"


# ==========================================
# 6. INPUT VALIDATION
# ==========================================

def test_empty_message():

    with pytest.raises(ValueError):
        detect_rules("")


def test_invalid_message():

    with pytest.raises(TypeError):
        detect_rules(123)


# ==========================================
# 7. RULE COUNT VALIDATION
# ==========================================

def test_rule_count():

    message = (
        "Your bank account will be blocked within "
        "10 minutes. Send your OTP immediately."
    )

    result = detect_rules(message)

    assert result["rule_count"] == len(result["evidence"])
