from datetime import datetime

content = """
Hôm nay tôi học về:
- Thì hiện tại đơn
- Cách dùng do/does
- Ví dụ cơ bản
"""

filename = datetime.now().strftime("note_%Y%m%d_%H%M.txt")

with open(f"A:/AI_SERVER/memory/notes/{filename}", "w", encoding="utf-8") as f:
    f.write(content)

print("Đã lưu ghi chép:", filename)
