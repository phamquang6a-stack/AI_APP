import ollama
from ai.prompts import SALES_PROMPT


def ai_reply(message: str) -> str:
    try:
        res = ollama.chat(
            model="qwen2.5:7b",
            messages=[
                {"role": "system", "content": SALES_PROMPT},
                {"role": "user", "content": message}
            ]
        )

        return res["message"]["content"].strip()

    except Exception as e:
        print("❌ AI reply error:", e)
        return "Dạ shop đã nhận được tin nhắn của mình ạ, shop sẽ phản hồi sớm nhé 😊"
