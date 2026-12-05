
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

            **analysis_result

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