from flask import Flask, request
from logic.customer_state import handle_facebook_message
from config import VERIFY_TOKEN

app = Flask(__name__)

@app.route("/webhook", methods=["GET", "POST"])
def webhook():
    # ===== VERIFY WEBHOOK =====
    if request.method == "GET":
        mode = request.args.get("hub.mode")
        token = request.args.get("hub.verify_token")
        challenge = request.args.get("hub.challenge")

        if mode == "subscribe" and token == VERIFY_TOKEN:
            return challenge, 200
        return "Forbidden", 403

    # ===== RECEIVE MESSAGE =====
    data = request.get_json()
    if not data:
        return "no data", 400

    for entry in data.get("entry", []):
        for event in entry.get("messaging", []):
            sender_id = event.get("sender", {}).get("id")
            if not sender_id:
                continue

            if "message" in event:
                # bỏ qua echo
                if event["message"].get("is_echo"):
                    continue

                text = event["message"].get("text")
                if not text:
                    continue

                handle_facebook_message(
                    user_id=sender_id,
                    message=text
                )

    return "ok", 200


def start_webhook():
    app.run(host="0.0.0.0", port=5000)


    
if __name__ == "__main__":
    start_webhook()
