
from flask import Flask, request, jsonify
from flask_cors import CORS

# ==========================================
# 1. IMPORT AI INTELLIGENCE ENGINE
# ==========================================

from intelligence.risk_assessment import assess_risk


# ==========================================
# 2. IMPORT QUIZ ENGINE
# ==========================================

from game.quiz_engine import (
    start_quiz,
    submit_answer,
    finish_quiz
)


# ==========================================
# 3. IMPORT BOT ARENA ENGINE
# ==========================================

from game.arena_engine import (
    start_arena,
    submit_arena_answer,
    finish_arena
)


# ==========================================
# 4. IMPORT AI SCAM CHALLENGE ENGINE
# ==========================================

from game.ai_challenge_engine import (
    start_challenge,
    submit_challenge_action,
    finish_challenge
)


# ==========================================
# 5. INITIALISE FLASK APPLICATION
# ==========================================

app = Flask(__name__)

CORS(app)


# ==========================================
# 6. FRONTEND RESPONSE ADAPTER
# ==========================================

def build_frontend_fields(message, analysis_result):

    risk_score = float(
        analysis_result.get("risk_score", 0)
    )

    frontend_score = round(
        risk_score / 10, 1
    )

    if risk_score >= 55:
        concern_level = "HIGH_CONCERN"

    elif risk_score >= 25:
        concern_level = "NEEDS_VERIFICATION"

    else:
        concern_level = "LOW_CONCERN"

    message_prediction = (
        "spam_or_suspicious_like"
        if risk_score >= 25
        else "legitimate_like"
    )

    def map_tactic(tactic):

        aliases = {
            "authority": "authority_impersonation"
        }

        return aliases.get(tactic, tactic)

    evidence_by_tactic = {}

    pressure_map = []

    for item in analysis_result.get("evidence", []):

        tactic = item.get("tactic")

        matched_text = item.get("matched_text")

        if not isinstance(tactic, str):
            continue

        if (
            not isinstance(matched_text, str)
            or not matched_text.strip()
        ):
            continue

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

    indicators = []

    for item in analysis_result.get("tactic_breakdown", []):

        tactic = item.get("tactic")

        if not tactic:
            continue

        tactic_evidence = evidence_by_tactic.get(
            tactic, []
        )

        indicators.append({

            "type": map_tactic(tactic),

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
# 7. API: HEALTH CHECK
# ==========================================

@app.route("/api/health", methods=["GET"])
def health():

    return jsonify({

        "status": "success",

        "message": "ScamPause MY Backend is running!"

    }), 200


# ==========================================
# 8. API: MESSAGE ANALYSIS
# ==========================================

@app.route("/api/analyze", methods=["POST"])
def analyze():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "status": "error",
            "message": "Invalid JSON request."
        }), 400

    message = data.get("message")

    language = data.get("language", "en")

    if not isinstance(message, str) or not message.strip():

        return jsonify({
            "status": "error",
            "message": "Please provide a valid message."
        }), 400

    message = message.strip()

    if len(message) > 5000:

        return jsonify({
            "status": "error",
            "message": "Message exceeds 5000 characters."
        }), 413

    if (
        not isinstance(language, str)
        or language not in ["en", "ms"]
    ):

        return jsonify({
            "status": "error",
            "message": "Unsupported language."
        }), 400

    try:

        analysis_result = assess_risk(message)

        response = {

            "status": "success",

            "message": "Analysis completed successfully.",

            "analyzed_message": message,

            "language": language,

            **analysis_result,

            **build_frontend_fields(
                message,
                analysis_result
            )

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
# 9. GAME API: START QUIZ
# ==========================================

@app.route("/api/game/quiz/start", methods=["POST"])
def start_game_quiz():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "status": "error",
            "message": "Invalid JSON request."
        }), 400

    language = data.get("language", "en")

    question_count = data.get("question_count", 7)

    tactic = data.get("tactic")

    try:

        quiz = start_quiz(

            language=language,

            question_count=question_count,

            tactic=tactic

        )

        return jsonify({

            "status": "success",

            "message": "Quiz started successfully.",

            **quiz

        }), 200

    except (ValueError, TypeError) as error:

        return jsonify({
            "status": "error",
            "message": str(error)
        }), 400

    except Exception:

        app.logger.exception("Failed to start quiz.")

        return jsonify({
            "status": "error",
            "message": "An internal error occurred while starting the quiz."
        }), 500


# ==========================================
# 10. GAME API: SUBMIT QUIZ ANSWER
# ==========================================

@app.route("/api/game/quiz/answer", methods=["POST"])
def answer_game_quiz():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "status": "error",
            "message": "Invalid JSON request."
        }), 400

    try:

        result = submit_answer(

            session_id=data.get("session_id"),

            question_id=data.get("question_id"),

            selected_answer=data.get("selected_answer")

        )

        return jsonify({

            "status": "success",

            **result

        }), 200

    except (ValueError, TypeError) as error:

        return jsonify({
            "status": "error",
            "message": str(error)
        }), 400

    except Exception:

        app.logger.exception("Failed to submit quiz answer.")

        return jsonify({
            "status": "error",
            "message": "An internal error occurred while submitting the answer."
        }), 500


# ==========================================
# 11. GAME API: FINISH QUIZ
# ==========================================

@app.route("/api/game/quiz/finish", methods=["POST"])
def finish_game_quiz():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "status": "error",
            "message": "Invalid JSON request."
        }), 400

    try:

        result = finish_quiz(
            session_id=data.get("session_id")
        )

        return jsonify({

            "status": "success",

            "quiz_status": result["status"],

            "session_id": result["session_id"],

            "results": result["results"]

        }), 200

    except (ValueError, TypeError) as error:

        return jsonify({
            "status": "error",
            "message": str(error)
        }), 400

    except Exception:

        app.logger.exception("Failed to finish quiz.")

        return jsonify({
            "status": "error",
            "message": "An internal error occurred while finishing the quiz."
        }), 500


# ==========================================
# 12. BOT ARENA API: START GAME
# ==========================================

@app.route("/api/game/arena/start", methods=["POST"])
def start_bot_arena():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "status": "error",
            "message": "Invalid JSON request."
        }), 400

    try:

        result = start_arena(

            language=data.get("language", "en"),

            difficulty=data.get("difficulty"),

            scenario_count=data.get("scenario_count")

        )

        return jsonify({

            "status": "success",

            "message": "Bot Arena started successfully.",

            **result

        }), 201

    except (ValueError, TypeError) as error:

        return jsonify({
            "status": "error",
            "message": str(error)
        }), 400

    except Exception:

        app.logger.exception("Bot Arena start failed.")

        return jsonify({
            "status": "error",
            "message": "Unable to start Bot Arena."
        }), 500


# ==========================================
# 13. BOT ARENA API: SUBMIT ANSWER
# ==========================================

@app.route("/api/game/arena/answer", methods=["POST"])
def submit_bot_arena_answer():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "status": "error",
            "message": "Invalid JSON request."
        }), 400

    try:

        result = submit_arena_answer(

            session_id=data.get("session_id"),

            scenario_id=data.get("scenario_id"),

            selected_tactics=data.get("selected_tactics")

        )

        return jsonify(result), 200

    except (ValueError, TypeError) as error:

        return jsonify({
            "status": "error",
            "message": str(error)
        }), 400

    except Exception:

        app.logger.exception(
            "Bot Arena answer submission failed."
        )

        return jsonify({
            "status": "error",
            "message": "Unable to submit Bot Arena answer."
        }), 500


# ==========================================
# 14. BOT ARENA API: FINISH GAME
# ==========================================

@app.route("/api/game/arena/finish", methods=["POST"])
def finish_bot_arena():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "status": "error",
            "message": "Invalid JSON request."
        }), 400

    try:

        result = finish_arena(

            session_id=data.get("session_id")

        )

        return jsonify(result), 200

    except (ValueError, TypeError) as error:

        return jsonify({
            "status": "error",
            "message": str(error)
        }), 400

    except Exception:

        app.logger.exception(
            "Bot Arena completion failed."
        )

        return jsonify({
            "status": "error",
            "message": "Unable to finish Bot Arena."
        }), 500


# ==========================================
# 15. AI SCAM CHALLENGE API: START
# ==========================================

@app.route(
    "/api/game/ai-challenge/start",
    methods=["POST"]
)
def start_ai_challenge():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({

            "status": "error",

            "message": "Invalid JSON request."

        }), 400

    try:

        result = start_challenge(

            language=data.get("language", "en"),

            difficulty=data.get("difficulty"),

            scenario_count=data.get("scenario_count")

        )

        return jsonify({

            "status": "success",

            "message": "AI Scam Challenge started successfully.",

            **result

        }), 201

    except (ValueError, TypeError) as error:

        return jsonify({

            "status": "error",

            "message": str(error)

        }), 400

    except Exception:

        app.logger.exception(
            "AI Scam Challenge start failed."
        )

        return jsonify({

            "status": "error",

            "message": "Unable to start AI Scam Challenge."

        }), 500


# ==========================================
# 16. AI SCAM CHALLENGE API: SUBMIT ACTION
# ==========================================

@app.route(
    "/api/game/ai-challenge/action",
    methods=["POST"]
)
def submit_ai_challenge_action():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({

            "status": "error",

            "message": "Invalid JSON request."

        }), 400

    try:

        result = submit_challenge_action(

            session_id=data.get("session_id"),

            scenario_id=data.get("scenario_id"),

            selected_action=data.get("selected_action")

        )

        return jsonify(result), 200

    except (ValueError, TypeError) as error:

        return jsonify({

            "status": "error",

            "message": str(error)

        }), 400

    except Exception:

        app.logger.exception(
            "AI Scam Challenge action failed."
        )

        return jsonify({

            "status": "error",

            "message": "Unable to submit AI Scam Challenge action."

        }), 500


# ==========================================
# 17. AI SCAM CHALLENGE API: FINISH
# ==========================================

@app.route(
    "/api/game/ai-challenge/finish",
    methods=["POST"]
)
def finish_ai_challenge():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({

            "status": "error",

            "message": "Invalid JSON request."

        }), 400

    try:

        result = finish_challenge(

            session_id=data.get("session_id")

        )

        return jsonify(result), 200

    except (ValueError, TypeError) as error:

        return jsonify({

            "status": "error",

            "message": str(error)

        }), 400

    except Exception:

        app.logger.exception(
            "AI Scam Challenge completion failed."
        )

        return jsonify({

            "status": "error",

            "message": "Unable to finish AI Scam Challenge."

        }), 500


# ==========================================
# 18. RUN FLASK SERVER
# ==========================================

if __name__ == "__main__":

    app.run(

        host="127.0.0.1",

        port=5000,

        debug=True

    )
