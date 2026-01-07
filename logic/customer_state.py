import time

from ai.brain import ai_reply
from facebook.send_message import send_message
from notify.owner_notify import notify_owner
from storage.customers import get_customer, save_customer

PRICE_TIMEOUT = 600  # 10 phút


def handle_facebook_message(user_id: str, message: str):
    text = message.strip()
    lower = text.lower()

    # ===== LẤY / TẠO KHÁCH =====
    cust = get_customer(user_id)
    if not cust:
        cust = {
            "mode": "ai",               # ai | waiting_price | human
            "waiting_since": None,
            "notified_owner": False
        }
        save_customer(user_id, cust)

    # ===== CHỦ SHOP ĐANG TIẾP QUẢN =====
    if cust["mode"] == "human":
        # AI IM LẶNG HOÀN TOÀN
        return

    # ===== KHÁCH HỎI GIÁ =====
    if any(k in lower for k in ["giá", "bao nhiêu", "bn", "price"]):
        cust["mode"] = "waiting_price"
        cust["waiting_since"] = time.time()
        cust["notified_owner"] = False
        save_customer(user_id, cust)

        # báo cho chủ shop
        notify_owner(
            user_id=user_id,
            customer_message=text
        )

        send_message(
            user_id,
            "Dạ shop kiểm tra lại giá giúp mình ạ 😊"
        )
        return

    # ===== ĐANG CHỜ CHỦ SHOP BÁO GIÁ =====
    if cust["mode"] == "waiting_price":
        elapsed = time.time() - cust["waiting_since"]

        # quá 10 phút
        if elapsed > PRICE_TIMEOUT:
            send_message(
                user_id,
                "Dạ chủ cửa hàng đang đi vắng nên chưa hỏi được giá. "
                "Khi nào chủ về shop sẽ báo giá ngay cho mình ạ 🙏"
            )
        # trong 10 phút thì AI im
        return

    # ===== TRẢ LỜI BÌNH THƯỜNG BẰNG AI =====
    reply = ai_reply(text)
    send_message(user_id, reply)
