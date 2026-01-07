from flask import Blueprint, request, jsonify
from logic.customer_state import get_customer
from notify.owner_notify import notify_owner

# 🔹 TẠO BLUEPRINT
sales_api = Blueprint("sales_api", __name__)

# ===== LOGIC CŨ (GIỮ NGUYÊN) =====
def handle_customer_message(user_id, message):
    cust = get_customer(user_id)

    # nếu bạn đang tiếp quản → AI im
    if cust["mode"] == "human":
        return None

    # nếu khách hỏi giá
    if "giá" in message.lower():
        cust["mode"] = "waiting_price"
        cust["last_question"] = message

        notify_owner(
            f"📩 Khách {user_id} hỏi giá:\n{message}"
        )

        return "Dạ shop kiểm tra lại giá giúp mình ạ 😊"

    return "Dạ shop đã nhận được tin nhắn của mình ạ."

# ===== API DÙNG CHO APP / DASHBOARD =====
@sales_api.route("/api/sales/chat", methods=["POST"])
def sales_chat():
    data = request.json
    user_id = data.get("user_id")
    message = data.get("message")

    reply = handle_customer_message(user_id, message)

    return jsonify({
        "reply": reply
    })
