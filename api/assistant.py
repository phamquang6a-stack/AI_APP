from flask import Blueprint, request, jsonify
from ai.assistant_brain import assistant_reply

assistant_api = Blueprint("assistant_api", __name__)

@assistant_api.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    text = data.get("message", "").strip()

    if not text:
        return jsonify({"error": "message is required"}), 400

    reply = assistant_reply(text)
    return jsonify({"reply": reply})
