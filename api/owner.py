from flask import Blueprint, request, jsonify
from notify.owner_notify import get_owner_messages
from logic.customer_state import get_customer

owner_api = Blueprint("owner_api", __name__)

@owner_api.route("/messages")
def messages():
    return jsonify(get_owner_messages())

@owner_api.route("/reply", methods=["POST"])
def reply():
    data = request.json
    user_id = data["user_id"]
    price = data["price"]

    cust = get_customer(user_id)
    cust["mode"] = "normal"

    # sau này: gửi lại cho khách Facebook
    return jsonify({
        "status": "sent",
        "text": f"Dạ giá sản phẩm là {price} ạ."
    })
