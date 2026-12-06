
from flask import Flask, request, jsonify
from flask_cors import CORS

# Import ScamPause MY Risk Assessment Engine
from intelligence.risk_assessment import assess_risk

# ==========================================
# 1. INITIALISE FLASK APPLICATION
# ==========================================

app = Flask(__name__)

# Development CORS configuration
CORS(app)


# ==========================================
# FRONTEND RESPONSE ADAPTER
# ==========================================

def build_frontend_fields(message, analysis_result):

    # Convert backend risk score (0-100)
    # into frontend score (0-10)

    risk_score = float(analysis_result.get("risk_score", 0))

    frontend_score = round(risk_score / 10, 1)

    # Map backend risk levels to frontend levels

    if risk_score >= 55:
        concern_level = "HIGH_CONCERN"

    elif risk_score >= 25:
        concern_level = "NEEDS_VERIFICATION"

    else:
        concern_level = "LOW_CONCERN"

    # Use the final hybrid risk assessment
    # rather than relying only on Model 1.

    message_prediction = (
        "spam_or_suspicious_like"
        if risk_score >= 25
        else "legitimate_like"
    )

    # Map backend tactic names to frontend names

    def map_tactic(tactic):

        aliases = {
            "authority": "authority_impersonation"
        }

        return aliases.get(tactic, tactic)

    # Organise evidence by tactic

    evidence_by_tactic = {}

    pressure_map = []

    for item in analysis_result.get("evidence", []):

        tactic = item.get("tactic")

        matched_text = item.get("matched_text")

        if not isinstance(tactic, str):
            continue

        if not isinstance(matched_text, str) or not matched_text.strip():
            continue

        # Only return evidence actually found in the message.

        if matched_text.casefold() not in message.casefold():
            continue

        frontend_tactic = map_tactic(tactic)

        evidence_by_tactic.setdefault(tactic, [])

        if matched_text not in evidence_by_tactic[tactic]:

            evidence_by_tactic[tactic].append(matched_text)

            pressure_map.append({

                "tactic": frontend_tactic,

                "evidence": matched_text

            })

    # Generate frontend indicators

    indicators = []

    for item in analysis_result.get("tactic_breakdown", []):

        tactic = item.get("tactic")

        if not tactic:
            continue

        tactic_evidence = evidence_by_tactic.get(tactic, [])

        indicators.append({

            "type": map_tactic(tactic),

            # Empty when ML detects a tactic without
            # an exact phrase matched by the rule engine.

            "evidence": (
                tactic_evidence[0]
                if tactic_evidence
                else ""
            ),

            "explanation": item.get(
                "explanation",
                "Potential social engineering tactic detected."
            )

        })

    # Map safety recommendations

    recommended_actions = analysis_result.get(
        "recommendations", []
    )

    return {

        "concern_level": concern_level,

        "score": frontend_score,

        "message_prediction": message_prediction,

        "indicators": indicators,

        "pressure_map": pressure_map,

        "recommended_actions": recommended_actions

    }


# ==========================================
# 2. API: HEALTH CHECK
# ==========================================

@app.route("/api/health", methods=["GET"])
def health():

    return jsonify({
        "status": "success",
        "message": "ScamPause MY Backend is running!"
    }), 200

# ==========================================
# 3. API: MESSAGE ANALYSIS
# ==========================================

@app.route("/api/analyze", methods=["POST"])
def analyze():

    data = request.get_json(silent=True)

    # Validate JSON
    if not isinstance(data, dict):

        return jsonify({
            "status": "error",
            "message": "Invalid JSON request."
        }), 400

    message = data.get("message")

    language = data.get("language", "en")

    # Validate message
    if not isinstance(message, str) or not message.strip():

        return jsonify({
            "status": "error",
            "message": "Please provide a valid message."
        }), 400

    message = message.strip()

    # Validate message length
    if len(message) > 5000:

        return jsonify({
            "status": "error",
            "message": "Message exceeds 5000 characters."
        }), 413

    # Validate language
    if not isinstance(language, str) or language not in ["en", "ms"]:

        return jsonify({
            "status": "error",
            "message": "Unsupported language."
        }), 400

    # --------------------------------------
    # RUN REAL AI AND HYBRID ANALYSIS
    # --------------------------------------

    try:

        analysis_result = assess_risk(message)

        # ----------------------------------
        # RETURN FINAL ANALYSIS
        # ----------------------------------

        response = {

    "status": "success",

    "message": "Analysis completed successfully.",

    "analyzed_message": message,

    "language": language,

    # Preserve original backend results
    **analysis_result,

    # Add frontend-compatible results
    **build_frontend_fields(message, analysis_result)

}

        return jsonify(response), 200

    except (ValueError, TypeError) as error:

        return jsonify({

            "status": "error",

            "message": str(error)

        }), 400

    except Exception:

        app.logger.exception(
            "ScamPause MY message analysis failed."
        )

        return jsonify({

            "status": "error",

            "message": "An internal error occurred during message analysis."

        }), 500

# ==========================================
# 4. RUN FLASK SERVER
# ==========================================

if __name__ == "__main__":

    app.run(

        host="127.0.0.1",

        port=5000,

        debug=True

    )