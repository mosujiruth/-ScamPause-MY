
from flask import Flask, request, jsonify
from flask_cors import CORS

# Initialise Flask application
app = Flask(__name__)

# Development CORS configuration
CORS(app)

# API 1: Check whether backend is running
@app.route("/api/health", methods=["GET"])
def health():

    return jsonify({
        "status": "success",
        "message": "ScamPause MY Backend is running!"
    }), 200

# API 2: Receive suspicious messages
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

    # Validate message
    if not isinstance(message, str) or not message.strip():
        return jsonify({
            "status": "error",
            "message": "Please provide a valid message."
        }), 400

    # Limit message length
    if len(message) > 5000:
        return jsonify({
            "status": "error",
            "message": "Message exceeds 5000 characters."
        }), 413

    # Validate language
    if language not in ["en", "ms"]:
        return jsonify({
            "status": "error",
            "message": "Unsupported language."
        }), 400

    # Temporary response until ML models are integrated
    return jsonify({
        "status": "pending",
        "message": "Backend is working. ML analysis is not connected yet."
    }), 501


if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )