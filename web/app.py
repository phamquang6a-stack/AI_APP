from flask import Flask, render_template, request, jsonify
from logic.customer_state import get_all_customers, set_mode
from ai.brain import ai_reply
from logic.customer_state import handle_facebook_message

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("assistant.html")

@app.route("/assistant")
def assistant():
    return render_template("assistant.html")

@app.route("/assistant/chat", methods=["POST"])
def assistant_chat():
    data = request.get_json()
    user_msg = data.get("message", "")
    reply = ai_reply(user_msg)
    return jsonify({"reply": reply})

@app.route("/owner")
def owner():
    return render_template("owner.html")

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")

# lấy danh sách khách
@app.route("/dashboard/customers")
def dashboard_customers():
    return jsonify(get_all_customers())

# chat với AI trợ lý
@app.route("/dashboard/assistant", methods=["POST"])
def dashboard_assistant():
    msg = request.json.get("message", "")
    reply = ai_reply(msg)
    return jsonify({"reply": reply})

# takeover / trả lại cho AI
@app.route("/dashboard/takeover", methods=["POST"])
def dashboard_takeover():
    user_id = request.json["user_id"]
    mode = request.json["mode"]  # human | ai
    set_mode(user_id, mode)
    return jsonify({"ok": True})

if __name__ == "__main__":
    app.run(port=8000, debug=True)
