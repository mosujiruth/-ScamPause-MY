
import pytest

from intelligence.risk_assessment import (
    assess_risk_from_analysis,
    get_risk_level
)


# ==========================================
# HELPER: CREATE MOCK HYBRID RESULT
# ==========================================

def create_hybrid_result(
    detected_tactics,
    ml_detected=None,
    rule_detected=None,
    evidence=None
):

    ml_detected = ml_detected or set()
    rule_detected = rule_detected or set()

    tactic_details = {}

    for tactic in detected_tactics:

        ml = tactic in ml_detected
        rule = tactic in rule_detected

        sources = []

        if ml:
            sources.append("ml_model")

        if rule:
            sources.append("rule_engine")

        tactic_details[tactic] = {
            "detected": True,
            "ml_detected": ml,
            "rule_detected": rule,
            "ml_score": 0.8,
            "sources": sources
        }

    return {
        "message_classification": {
            "predicted_label": "spam_or_suspicious_like"
        },

        "social_engineering": {
            "detected_tactics": detected_tactics,
            "tactic_details": tactic_details
        },

        "rule_analysis": {
            "evidence": evidence or []
        }
    }


# ==========================================
# 1. RISK LEVEL BOUNDARIES
# ==========================================

@pytest.mark.parametrize("score, expected", [

    (0, "low"),
    (24, "low"),
    (25, "medium"),
    (54, "medium"),
    (55, "high"),
    (100, "high")

])

def test_risk_level_boundaries(score, expected):

    assert get_risk_level(score) == expected


# ==========================================
# 2. SINGLE TACTIC SCORING
# ==========================================

def test_single_tactic_score():

    hybrid = create_hybrid_result(["urgency"])

    result = assess_risk_from_analysis(
        "Act now!",
        hybrid
    )

    assert result["risk_score"] == 12
    assert result["risk_level"] == "low"
    assert result["risk_label"] == "Low Concern"


# ==========================================
# 3. COMBINATION BONUS
# ==========================================

def test_combination_bonus():

    hybrid = create_hybrid_result([
        "urgency",
        "fear"
    ])

    result = assess_risk_from_analysis(
        "Your account will be blocked.",
        hybrid
    )

    assert result["scoring_details"]["base_score"] == 30

    assert result["scoring_details"]["combination_bonus"] == 5

    assert result["risk_score"] == 35


# ==========================================
# 4. SOURCE AGREEMENT BONUS
# ==========================================

def test_source_agreement_bonus():

    hybrid = create_hybrid_result(
        ["urgency", "fear"],
        ml_detected={"urgency", "fear"},
        rule_detected={"urgency", "fear"}
    )

    result = assess_risk_from_analysis(
        "Your account will be blocked.",
        hybrid
    )

    assert result["scoring_details"]["source_agreement_bonus"] == 6

    assert result["risk_score"] == 41


# ==========================================
# 5. SOURCE BONUS MAXIMUM CAP
# ==========================================

def test_source_bonus_cap():

    tactics = [
        "urgency",
        "fear",
        "authority",
        "secrecy"
    ]

    hybrid = create_hybrid_result(
        tactics,
        ml_detected=set(tactics),
        rule_detected=set(tactics)
    )

    result = assess_risk_from_analysis(
        "Suspicious message.",
        hybrid
    )

    assert result["scoring_details"]["source_agreement_bonus"] == 9


# ==========================================
# 6. MAXIMUM RISK SCORE
# ==========================================

def test_risk_score_cannot_exceed_100():

    tactics = [
        "urgency",
        "fear",
        "authority",
        "secrecy",
        "financial_pressure",
        "credential_request",
        "unrealistic_reward"
    ]

    hybrid = create_hybrid_result(
        tactics,
        ml_detected=set(tactics),
        rule_detected=set(tactics)
    )

    result = assess_risk_from_analysis(
        "Extremely suspicious message.",
        hybrid
    )

    assert result["risk_score"] == 100
    assert result["risk_level"] == "high"


# ==========================================
# 7. RECOMMENDATIONS
# ==========================================

def test_recommendations_generated():

    hybrid = create_hybrid_result([
        "urgency",
        "fear"
    ])

    result = assess_risk_from_analysis(
        "Your account will be blocked.",
        hybrid
    )

    assert len(result["recommendations"]) == 2

    assert all(
        isinstance(item, str)
        for item in result["recommendations"]
    )


# ==========================================
# 8. NORMAL MESSAGE
# ==========================================

def test_no_detected_tactics():

    hybrid = create_hybrid_result([])

    result = assess_risk_from_analysis(
        "Hey, see you tomorrow!",
        hybrid
    )

    assert result["risk_score"] == 0
    assert result["risk_level"] == "low"
    assert result["detected_tactics"] == []

    assert len(result["recommendations"]) == 1

    assert "does not guarantee" in result["explanation"]


# ==========================================
# 9. EVIDENCE MATCHING
# ==========================================

def test_evidence_matches_tactic():

    evidence = [
        {
            "tactic": "urgency",
            "matched_text": "immediately"
        },
        {
            "tactic": "fear",
            "matched_text": "account blocked"
        }
    ]

    hybrid = create_hybrid_result(
        ["urgency", "fear"],
        evidence=evidence
    )

    result = assess_risk_from_analysis(
        "Your account is blocked.",
        hybrid
    )

    breakdown = result["tactic_breakdown"]

    urgency = next(
        item for item in breakdown
        if item["tactic"] == "urgency"
    )

    assert urgency["evidence"] == ["immediately"]


# ==========================================
# 10. MESSAGE CLASSIFICATION PRESERVED
# ==========================================

def test_message_classification_preserved():

    hybrid = create_hybrid_result(["urgency"])

    result = assess_risk_from_analysis(
        "Act now!",
        hybrid
    )

    assert result["message_classification"] == hybrid[
        "message_classification"
    ]


# ==========================================
# 11. INVALID MESSAGE TYPE
# ==========================================

def test_invalid_message_type():

    hybrid = create_hybrid_result([])

    with pytest.raises(TypeError):

        assess_risk_from_analysis(123, hybrid)


# ==========================================
# 12. EMPTY MESSAGE
# ==========================================

def test_empty_message():

    hybrid = create_hybrid_result([])

    with pytest.raises(ValueError):

        assess_risk_from_analysis("", hybrid)


# ==========================================
# 13. INVALID HYBRID RESULT
# ==========================================

def test_invalid_hybrid_result_type():

    with pytest.raises(TypeError):

        assess_risk_from_analysis(
            "Test message",
            []
        )


# ==========================================
# 14. MISSING SOCIAL ENGINEERING DATA
# ==========================================

def test_missing_social_engineering():

    hybrid = {
        "rule_analysis": {
            "evidence": []
        }
    }

    with pytest.raises(ValueError):

        assess_risk_from_analysis(
            "Test message",
            hybrid
        )


# ==========================================
# 15. INVALID DETECTED TACTICS
# ==========================================

def test_invalid_detected_tactics():

    hybrid = {
        "social_engineering": {
            "detected_tactics": "urgency",
            "tactic_details": {}
        }
    }

    with pytest.raises(ValueError):

        assess_risk_from_analysis(
            "Test message",
            hybrid
        )


# ==========================================
# 16. INVALID TACTIC DETAILS
# ==========================================

def test_invalid_tactic_details():

    hybrid = {
        "social_engineering": {
            "detected_tactics": [],
            "tactic_details": []
        }
    }

    with pytest.raises(ValueError):

        assess_risk_from_analysis(
            "Test message",
            hybrid
        )
