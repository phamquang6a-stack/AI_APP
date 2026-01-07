import os
from datetime import datetime

BASE_DIR = "A:/AI_SERVER"
NOTES_DIR = f"{BASE_DIR}/memory/notes"

def save_note(content):
    os.makedirs(NOTES_DIR, exist_ok=True)
    filename = datetime.now().strftime("note_%Y%m%d_%H%M.txt")
    path = os.path.join(NOTES_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return filename

def list_notes():
    if not os.path.exists(NOTES_DIR):
        return []
    files = sorted(os.listdir(NOTES_DIR), reverse=True)
    return files

def read_note(filename):
    path = os.path.join(NOTES_DIR, filename)
    if not os.path.exists(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def process_input(text):
    t = text.lower().strip()

    # Ghi chép
    if t.startswith("ghi chép"):
        content = text[8:].strip()
        file = save_note(content)
        return f"Đã ghi chép xong. File: {file}"

    # Hỏi ghi chép
    if "ghi chép" in t and ("đâu" in t or "xem" in t):
        notes = list_notes()
        if not notes:
            return "Hiện chưa có ghi chép nào."
        latest = notes[0]
        content = read_note(latest)
        preview = content[:300]
        return (
            f"Ghi chép gần nhất là: {latest}\n"
            f"Nội dung tóm tắt:\n{preview}"
        )

    return "Tôi có thể ghi chép và tìm lại ghi chép cho bạn."

if __name__ == "__main__":
    while True:
        user_input = input("Bạn: ")
        if user_input.lower() in ["exit", "quit"]:
            break
        print("AI:", process_input(user_input))
