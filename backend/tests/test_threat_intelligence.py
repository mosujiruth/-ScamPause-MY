
import pytest

from intelligence.threat_intelligence import analyze_threat
from intelligence.ml_engine import TACTIC_LABELS


# ==========================================
# 1. OUTPUT STRUCTURE
# ==========================================

def test_hybrid_output_structure():

    message = (
        "Your bank account will be blocked within "
        "10 minutes. Send your OTP immediately."
    )

    result = analyze_threat(message)

    assert "message_classification" in result
    assert "social_engineering" in result
    assert "rule_analysis" in result
    assert "engine_information" in result


# ==========================================
# 2. ALL SEVEN TACTICS
# ==========================================

def test_all_tactics_have_details():

    result = analyze_threat(
        "Send your OTP immediately."
    )

    details = result["social_engineering"]["tactic_details"]

    assert set(details.keys()) == set(TACTIC_LABELS)


# ==========================================
# 3. RULE ENGINE DETECTION
# ==========================================

def test_rule_detects_multiple_tactics():

    message = (
        "Your bank account will be blocked within "
        "10 minutes. Send your OTP immediately."
    )

    result = analyze_threat(message)

    detected = result["social_engineering"]["rule_detected_tactics"]

    expected = {
        "urgency",
        "fear",
        "credential_request"
    }

    assert expected.issubset(set(detected))


# ==========================================
# 4. COMBINED DETECTION CONSISTENCY
# ==========================================

def test_combined_detection_consistency():

    result = analyze_threat(
        "Your bank account will be blocked within "
        "10 minutes. Send your OTP immediately."
    )

    social = result["social_engineering"]

    expected = [
        tactic
        for tactic in TACTIC_LABELS
        if social["tactic_details"][tactic]["detected"]
    ]

    assert social["detected_tactics"] == expected


# ==========================================
# 5. SOURCE ATTRIBUTION
# ==========================================

def test_detection_sources():

    result = analyze_threat(
        "Your bank account will be blocked within "
        "10 minutes. Send your OTP immediately."
    )

    details = result["social_engineering"]["tactic_details"]

    for tactic, item in details.items():

        expected_sources = []

        if item["ml_detected"]:
            expected_sources.append("ml_model")

        if item["rule_detected"]:
            expected_sources.append("rule_engine")

        assert item["sources"] == expected_sources

        assert item["detected"] == bool(expected_sources)


# ==========================================
# 6. ML SCORE VALIDATION
# ==========================================

def test_ml_scores_are_valid():

    result = analyze_threat(
        "Send your OTP immediately."
    )

    details = result["social_engineering"]["tactic_details"]

    for tactic in TACTIC_LABELS:

        score = details[tactic]["ml_score"]

        assert 0 <= score <= 1


# ==========================================
# 7. RULE EVIDENCE VALIDATION
# ==========================================

def test_rule_evidence_structure():

    result = analyze_threat(
        "Send your OTP immediately."
    )

    evidence = result["rule_analysis"]["evidence"]

    assert len(evidence) > 0

    for item in evidence:

        assert "tactic" in item
        assert "matched_text" in item
        assert "context" in item
        assert "explanation" in item
        assert "source" in item


# ==========================================
# 8. RULE COUNT VALIDATION
# ==========================================

def test_rule_count():

    result = analyze_threat(
        "Your bank account will be blocked within "
        "10 minutes. Send your OTP immediately."
    )

    rule_analysis = result["rule_analysis"]

    assert rule_analysis["rule_count"] == len(
        rule_analysis["evidence"]
    )


# ==========================================
# 9. EMPTY MESSAGE VALIDATION
# ==========================================

def test_empty_message():

    with pytest.raises(ValueError):

        analyze_threat("")


# ==========================================
# 10. INVALID MESSAGE VALIDATION
# ==========================================

def test_invalid_message():

    with pytest.raises(TypeError):

        analyze_threat(123)
