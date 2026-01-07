import requests
from config import PAGE_ACCESS_TOKEN, OWNER_FB_ID

def notify_owner(customer_id: str, message: str):
    print("DEBUG notify_owner called:", customer_id, message)

    text = (
        "🔔 KHÁCH HỎI GIÁ\n\n"
        f"👤 Khách ID: {customer_id}\n"
        f"💬 Nội dung: {message}\n\n"
        "👉 Trả lời bằng cú pháp:\n"
        "price: <giá sản phẩm>\n\n"
        "Ví dụ:\n"
        "price: 12.500.000"
    )

    url = "https://graph.facebook.com/v18.0/me/messages"
    payload = {
        "recipient": {"id": OWNER_FB_ID},
        "message": {"text": text}
    }
    params = {"access_token": PAGE_ACCESS_TOKEN}

    r = requests.post(url, params=params, json=payload)

    if r.status_code != 200:
        print("❌ notify_owner error:", r.text)
