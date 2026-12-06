
import pytest
import app as app_module


# ==========================================
# HELPER: SAMPLE ANALYSIS RESULT
# ==========================================

def create_analysis_result(risk_score=88):

    return {
        "risk_score": risk_score,

        "risk_level": (
            "high" if risk_score >= 55
            else "medium" if risk_score >= 25
            else "low"
        ),

        "risk_label": (
            "High Concern" if risk_score >= 55
            else "Medium Concern" if risk_score >= 25
            else "Low Concern"
        ),

        "detected_tactics": [
            "urgency",
            "fear",
            "credential_request"
        ],

        "evidence": [
            {
                "tactic": "urgency",
                "matched_text": "immediately"
            },
            {
                "tactic": "fear",
                "matched_text": "account will be blocked"
            },
            {
                "tactic": "credential_request",
                "matched_text": "Send your OTP"
            }
        ],

        "explanation": "Potential social engineering indicators detected.",

        "recommendations": [
            "Pause before responding.",
            "Verify the sender independently."
        ],

        "tactic_breakdown": [
            {
                "tactic": "urgency",
                "explanation": "The message creates time pressure."
            },
            {
                "tactic": "fear",
                "explanation": "The message uses possible threats."
            },
            {
                "tactic": "credential_request",
                "explanation": "The message requests sensitive information."
            }
        ],

        "scoring_details": {
            "base_score": 60,
            "combination_bonus": 25,
            "source_agreement_bonus": 3,
            "final_score": risk_score
        }
    }


# ==========================================
# FIXTURE: FLASK TEST CLIENT
# ==========================================

@pytest.fixture
def client():

    app_module.app.config["TESTING"] = True

    with app_module.app.test_client() as client:

        yield client


# ==========================================
# 1. HEALTH CHECK
# ==========================================

def test_health_endpoint(client):

    response = client.get("/api/health")

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "success"

    assert "running" in data["message"]


# ==========================================
# 2. SUCCESSFUL ENGLISH ANALYSIS
# ==========================================

def test_english_message_analysis(client, monkeypatch):

    monkeypatch.setattr(
        app_module,
        "assess_risk",
        lambda message: create_analysis_result()
    )

    response = client.post(
        "/api/analyze",
        json={
            "message": (
                "Your bank account will be blocked within "
                "10 minutes. Send your OTP immediately."
            ),
            "language": "en"
        }
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "success"

    assert data["language"] == "en"

    assert data["risk_score"] == 88

    assert data["concern_level"] == "HIGH_CONCERN"

    assert data["score"] == 8.8

    assert data["message_prediction"] == "spam_or_suspicious_like"


# ==========================================
# 3. SUCCESSFUL MALAY ANALYSIS
# ==========================================

def test_malay_message_analysis(client, monkeypatch):

    monkeypatch.setattr(
        app_module,
        "assess_risk",
        lambda message: create_analysis_result()
    )

    response = client.post(
        "/api/analyze",
        json={
            "message": (
                "Akaun bank anda akan disekat. "
                "Hantar kod OTP sekarang."
            ),
            "language": "ms"
        }
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "success"

    assert data["language"] == "ms"


# ==========================================
# 4. FRONTEND RESPONSE STRUCTURE
# ==========================================

def test_frontend_response_fields(client, monkeypatch):

    monkeypatch.setattr(
        app_module,
        "assess_risk",
        lambda message: create_analysis_result()
    )

    response = client.post(
        "/api/analyze",
        json={
            "message": (
                "Your bank account will be blocked within "
                "10 minutes. Send your OTP immediately."
            ),
            "language": "en"
        }
    )

    data = response.get_json()

    assert "indicators" in data

    assert "pressure_map" in data

    assert "recommended_actions" in data

    assert len(data["indicators"]) == 3

    assert len(data["pressure_map"]) == 3


# ==========================================
# 5. RISK LEVEL MAPPING
# ==========================================

@pytest.mark.parametrize("score, expected", [

    (0, "LOW_CONCERN"),
    (24, "LOW_CONCERN"),
    (25, "NEEDS_VERIFICATION"),
    (54, "NEEDS_VERIFICATION"),
    (55, "HIGH_CONCERN"),
    (100, "HIGH_CONCERN")

])

def test_frontend_risk_mapping(
    client,
    monkeypatch,
    score,
    expected
):

    monkeypatch.setattr(
        app_module,
        "assess_risk",
        lambda message: create_analysis_result(score)
    )

    response = client.post(
        "/api/analyze",
        json={
            "message": "Test message",
            "language": "en"
        }
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["concern_level"] == expected

    assert data["score"] == round(score / 10, 1)


# ==========================================
# 6. INVALID JSON
# ==========================================

def test_invalid_json(client):

    response = client.post(
        "/api/analyze",
        data="{invalid json",
        content_type="application/json"
    )

    assert response.status_code == 400

    assert response.get_json()["status"] == "error"


# ==========================================
# 7. MISSING MESSAGE
# ==========================================

def test_missing_message(client):

    response = client.post(
        "/api/analyze",
        json={
            "language": "en"
        }
    )

    assert response.status_code == 400


# ==========================================
# 8. EMPTY MESSAGE
# ==========================================

def test_empty_message(client):

    response = client.post(
        "/api/analyze",
        json={
            "message": "",
            "language": "en"
        }
    )

    assert response.status_code == 400


# ==========================================
# 9. INVALID MESSAGE TYPE
# ==========================================

def test_invalid_message_type(client):

    response = client.post(
        "/api/analyze",
        json={
            "message": 12345,
            "language": "en"
        }
    )

    assert response.status_code == 400


# ==========================================
# 10. UNSUPPORTED LANGUAGE
# ==========================================

def test_unsupported_language(client):

    response = client.post(
        "/api/analyze",
        json={
            "message": "Your account is blocked.",
            "language": "fr"
        }
    )

    assert response.status_code == 400


# ==========================================
# 11. INVALID LANGUAGE TYPE
# ==========================================

def test_invalid_language_type(client):

    response = client.post(
        "/api/analyze",
        json={
            "message": "Test message",
            "language": 123
        }
    )

    assert response.status_code == 400


# ==========================================
# 12. MESSAGE LENGTH LIMIT
# ==========================================

def test_message_length_limit(client):

    response = client.post(
        "/api/analyze",
        json={
            "message": "A" * 5001,
            "language": "en"
        }
    )

    assert response.status_code == 413


# ==========================================
# 13. INTERNAL SERVER ERROR HANDLING
# ==========================================

def test_internal_server_error(client, monkeypatch):

    def failing_analysis(message):

        raise RuntimeError("Simulated engine failure")

    monkeypatch.setattr(
        app_module,
        "assess_risk",
        failing_analysis
    )

    response = client.post(
        "/api/analyze",
        json={
            "message": "Test message",
            "language": "en"
        }
    )

    assert response.status_code == 500

    data = response.get_json()

    assert data["status"] == "error"

    assert (
        data["message"]
        == "An internal error occurred during message analysis."
    )
