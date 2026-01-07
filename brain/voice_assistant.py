import os
import time
import tempfile
import subprocess
from datetime import datetime
from datetime import timedelta

import whisper
import sounddevice as sd
import soundfile as sf
import keyboard
import ollama
import numpy as np

# ===== CONFIG =====
BASE_DIR = "A:/AI_SERVER"
NOTES_DIR = os.path.join(BASE_DIR, "memory", "notes")
SAMPLE_RATE = 16000
RECORD_SECONDS = 6

os.makedirs(NOTES_DIR, exist_ok=True)

# ===== CONVERSATION MEMORY =====
conversation_history = []
MAX_HISTORY = 6  # số lượt nói được nhớ

# ===== LOAD WHISPER =====
whisper_model = whisper.load_model("large-v2", device="cuda")

# ===== WAKE WORD WHISPER (NHẸ) =====
wake_whisper = whisper.load_model("tiny", device="cuda")

# ===== PIPER TTS CONFIG =====
PIPER_EXE = os.path.join(
    BASE_DIR, "voice", "tts", "piper", "piper.exe"
)

VOICE_MODEL = os.path.join(
    BASE_DIR, "voice", "tts", "models", "vi_VN-vais1000-medium.onnx"
)
# ===== MULTI-LANGUAGE TTS MODELS =====
VOICE_MODELS = {
    "vi": os.path.join(BASE_DIR, "voice", "tts", "models", "vi_VN-vais1000-medium.onnx"),
    "en": os.path.join(BASE_DIR, "voice", "tts", "models", "en_US-amy-medium.onnx"),
    "ja": os.path.join(BASE_DIR, "voice", "tts", "models", "ja_JP-kokoro-medium.onnx"),
    "de": os.path.join(BASE_DIR, "voice", "tts", "models", "de_DE-thorsten-medium.onnx"),
}

print("🔍 Piper:", PIPER_EXE)
print("🔍 Voice model:", VOICE_MODEL)
print("📂 Piper exists:", os.path.exists(PIPER_EXE))
print("📂 Model exists:", os.path.exists(VOICE_MODEL))

def normalize_text(text: str) -> str:
    text = text.strip()
    if not text.endswith((".", "!", "?")):
        text += "."
    return text
import re

def detect_language(text: str) -> str:
    # Nhật
    if re.search(r"[ぁ-んァ-ン一-龯]", text):
        return "ja"
    # Đức (ký tự đặc trưng)
    if re.search(r"[äöüß]", text.lower()):
        return "de"
    # English: chỉ khi phần lớn là chữ Latin
    latin = re.findall(r"[a-zA-Z]", text)
    if latin and len(latin) / max(len(text), 1) > 0.6:
        return "en"
    return "vi"

def speak(text):
    try:
        # Tách theo dấu ngoặc kép → ưu tiên đọc chính xác từ cần học
        parts = re.split(r'(".*?")', text)

        for part in parts:
            if not part.strip():
                continue

            clean = part.strip('"')
            lang = detect_language(clean)

            model_path = VOICE_MODELS.get(lang, VOICE_MODELS["vi"])
            if not os.path.exists(model_path):
                continue

            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
                wav_path = tmp.name

            cmd = [
                PIPER_EXE,
                "--model", model_path,
                "--output_file", wav_path,
                "--sentence_silence", "0.4",
                "--length_scale", "1.1"
            ]

            subprocess.run(
                cmd,
                input=clean.encode("utf-8"),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=True
            )

            audio, sr = sf.read(wav_path, dtype="float32")
            sd.play(audio, samplerate=sr)
            sd.wait()
            os.remove(wav_path)

    except Exception as e:
        print("❌ Lỗi TTS đa ngôn ngữ:", e)


# ===== MIC =====
print("=== INPUT DEVICES ===")
devices = sd.query_devices()
for i, d in enumerate(devices):
    if d["max_input_channels"] > 0:
        print(i, d["name"])

MIC_DEVICE_ID = int(input("Nhập ID mic bạn muốn dùng: "))

mic_on = False

def toggle_mic():
    global mic_on
    mic_on = not mic_on
    print("🎙️ Mic ON" if mic_on else "🔇 Mic OFF")

keyboard.add_hotkey("F9", toggle_mic)
print("Nhấn F9 để bật/tắt mic")

# ===== AUDIO RECORD =====
def record_audio():
    audio = sd.rec(
        int(RECORD_SECONDS * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32",
        device=MIC_DEVICE_ID
    )
    sd.wait()
    return audio.flatten()

# ===== WHISPER =====
def transcribe(audio):
    result = whisper_model.transcribe(
        audio,
        language="vi",
        task="transcribe",
        beam_size=5,
        best_of=5,
        temperature=0.0,
        initial_prompt="Đây là tiếng Việt, ngữ cảnh ghi chép học tập.",
        condition_on_previous_text=False
    )
    return result["text"].strip()
def check_pronunciation(expected, spoken):
    prompt = f"""
So sánh phát âm.

Câu chuẩn:
{expected}

Người học nói:
{spoken}

Hãy:
- Nói ĐÚNG hay SAI
- Nếu sai, chỉ ra sai ở đâu
- Gợi ý cách sửa NGẮN GỌN
Viết tiếng Việt.
"""
    res = ollama.chat(
        model="qwen2.5:7b",
        messages=[{"role": "user", "content": prompt}]
    )
    return res["message"]["content"].strip()

# ===== AI HIỂU Ý =====
def understand_and_fix(text):
    global conversation_history, mode

    system_prompt = f"""
Bạn là trợ lý AI tiếng Việt.

CHẾ ĐỘ HIỆN TẠI: {mode}

⚠️ BẮT BUỘC tuân thủ:

- Luôn trả về MỘT trong hai dạng:
  [NOTE] hoặc [CHAT]
- Luôn viết tiếng Việt CÓ DẤU
- Không được trả lời tự do ngoài định dạng

=== HÀNH VI THEO CHẾ ĐỘ ===

Nếu CHẾ ĐỘ = normal:
- Trò chuyện ngắn gọn
- Giải thích vừa đủ

Nếu CHẾ ĐỘ = study:
- Giải thích bài bản, từng bước
- Ưu tiên kiến thức học tập
- Có thể hỏi lại người dùng để kiểm tra hiểu bài
- Sửa lỗi thuật ngữ học tập (ví dụ: thì hiện tại đơn)

=== ĐỊNH DẠNG ===

Nếu là GHI CHÉP / KIẾN THỨC:
[NOTE]
<nội dung ghi chép đã sửa>

Nếu là HỎI ĐÁP / GIẢI THÍCH:
[CHAT]
<nội dung trả lời>
"""

    messages = [{"role": "system", "content": system_prompt}]

    for msg in conversation_history:
        messages.append(msg)

    messages.append({"role": "user", "content": text})

    res = ollama.chat(
        model="qwen2.5:7b",
        messages=messages
    )

    reply = res["message"]["content"].strip()

    # ÉP AN TOÀN
    if not (reply.startswith("[NOTE]") or reply.startswith("[CHAT]")):
        reply = "[CHAT]\n" + reply

    conversation_history.append({"role": "user", "content": text})
    conversation_history.append({"role": "assistant", "content": reply})

    if len(conversation_history) > MAX_HISTORY * 2:
        conversation_history = conversation_history[-MAX_HISTORY * 2:]

    return reply

# ===== SAVE NOTE =====
def save_note(content):
    filename = datetime.now().strftime("note_%Y%m%d_%H%M.txt")
    path = os.path.join(NOTES_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return filename
def save_progress(note):
    date = datetime.now().strftime("%Y-%m-%d")
    memory_dir = os.path.join(BASE_DIR, "memory")
    os.makedirs(memory_dir, exist_ok=True)

    path = os.path.join(BASE_DIR, "memory", f"progress_{date}.txt")
    with open(path, "a", encoding="utf-8") as f:
        f.write(note + "\n")
def create_study_plan():
    weak = ", ".join(learning_memory["weak_topics"].keys()) or "kiến thức cơ bản"
    level = learning_memory["level"]

    prompt = f"""
Hãy tạo một giáo trình học 7 ngày.
Trình độ: {level}
Phần học yếu: {weak}

Yêu cầu:
- Mỗi ngày 1 mục rõ ràng
- Phù hợp tự học
- Ngắn gọn, dễ hiểu
- Viết tiếng Việt
"""

    res = ollama.chat(
        model="qwen2.5:7b",
        messages=[{"role": "user", "content": prompt}]
    )

    plan = res["message"]["content"].strip()

    path = os.path.join(BASE_DIR, "memory", "study_plan_7_days.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(plan)

    return plan
def show_weak_topics():
    if not learning_memory["weak_topics"]:
        return "Hiện tại bạn chưa có phần học yếu rõ ràng."

    lines = ["Các phần bạn cần ôn lại:"]
    for topic, count in learning_memory["weak_topics"].items():
        lines.append(f"- {topic} (sai {count} lần)")

    return "\n".join(lines)

# ===== MAIN LOOP =====
def listen_for_wake_word():
    audio = sd.rec(
        int(2 * SAMPLE_RATE),  # nghe 2 giây
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32",
        device=MIC_DEVICE_ID
    )
    sd.wait()
    audio = audio.flatten()

    if np.abs(audio).mean() < 0.005:
        return False

    result = wake_whisper.transcribe(
        audio,
        language="vi",
        task="transcribe",
        temperature=0.0
    )

    text = result["text"].lower()
    print("👂 Wake heard:", text)

    wake_words = [
        "này ai",
        "này trợ lý",
        "hey ai",
        "ê ai"
    ]

    return any(w in text for w in wake_words)
# ===== MODE =====
mode = "normal"   # normal | study

wake_mode = True
last_sleep_time = 0
SLEEP_COOLDOWN = 3



# ===== STUDY STATE =====
study_state = {
    "quiz_mode": False,
    "last_question": None
}
score = {
    "correct": 0,
    "wrong": 0
}

# ===== LEARNING MEMORY =====
learning_memory = {
    "weak_topics": {},
    "current_topic": None,
    "level": "easy"
}

while True:

    # ===== WAKE WORD MODE =====
    if wake_mode and not mic_on:
        if time.time() - last_sleep_time > SLEEP_COOLDOWN:
            if listen_for_wake_word():
                mic_on = True
                wake_mode = False
                speak("Tôi đang nghe đây.")
        time.sleep(0.2)
        continue

    # ===== ACTIVE LISTEN MODE =====
    if mic_on:
        print("🎧 Đang nghe...")
        audio = record_audio()

        if np.abs(audio).mean() < 0.005:
            time.sleep(0.3)
            continue

        raw_text = transcribe(audio)
        print("📝 Whisper:", raw_text)
       
        if "đọc theo" in raw_text.lower():
            expected = raw_text.replace("đọc theo", "").strip()
            speak(f'Bạn hãy đọc lại: "{expected}"')
            audio = record_audio()
            spoken = transcribe(audio)

            feedback = check_pronunciation(expected, spoken)
            speak(feedback)
            print(feedback)
            continue

        # 📅 TẠO GIÁO TRÌNH 7 NGÀY
        if mode == "study" and "lập giáo trình" in raw_text.lower():
            speak("Tôi đang tạo giáo trình học bảy ngày cho bạn.")
            plan = create_study_plan()
            speak("Tôi đã tạo xong giáo trình học bảy ngày.")
            print(plan)
            continue
        # 📊 THỐNG KÊ PHẦN YẾU
        if mode == "study" and "tôi yếu phần nào" in raw_text.lower():
            report = show_weak_topics()
            speak(report)
            print(report)
            continue

        # 🎯 XÁC ĐỊNH CHỦ ĐỀ HỌC (chỉ khi người dùng nói về kiến thức)
        if mode == "study":
            if any(k in raw_text.lower() for k in ["thì", "cách", "ngữ pháp", "công thức", "định nghĩa"]):
                learning_memory["current_topic"] = raw_text.split("?")[0]



        # 📚 ÔN BÀI HÔM QUA
        if mode == "study" and "ôn lại bài hôm qua" in raw_text.lower():
            yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
            path = os.path.join(BASE_DIR, "memory", f"progress_{yesterday}.txt")

            if not os.path.exists(path):
                speak("Hôm qua bạn chưa học hoặc chưa có ghi chép.")
                continue

            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
              
            speak("Hôm qua bạn đã học những nội dung sau.")
            speak(content)
            continue

        # 🎓 CHUYỂN CHẾ ĐỘ HỌC
        study_on_commands = [
            "chuyển sang chế độ học",
            "vào chế độ học",
            "bật chế độ học",
            "học bài"
        ]

        study_off_commands = [
            "thoát chế độ học",
            "tắt chế độ học",
            "trở về bình thường"
        ]

        if any(cmd in raw_text.lower() for cmd in study_on_commands):
            mode = "study"
            speak("Đã chuyển sang chế độ học. Bạn muốn học về nội dung gì?")
            continue

        if any(cmd in raw_text.lower() for cmd in study_off_commands):
            mode = "normal"
            speak("Đã thoát chế độ học.")
            continue

        # 📝 KIỂM TRA KIẾN THỨC
        quiz_commands = [
            "kiểm tra tôi",
            "ra bài tập",
            "hỏi tôi",
            "test tôi"
        ] 

        if mode == "study" and any(cmd in raw_text.lower() for cmd in quiz_commands):
            study_state["quiz_mode"] = True
            speak("Được rồi. Tôi sẽ hỏi bạn một câu.")

            # ra câu hỏi
            question_prompt = f"""
            Hãy tạo 1 câu hỏi kiểm tra kiến thức.
            Chủ đề: {learning_memory['current_topic']}
            Độ khó: {learning_memory['level']}
            Chỉ trả về câu hỏi.
            """
            q = ollama.chat(
                model="qwen2.5:7b",
                messages=[
                    {"role": "system", "content": question_prompt},
                    {"role": "user", "content": raw_text}
                ]
            )["message"]["content"].strip()

            study_state["last_question"] = q
            speak(q)
            continue

        # 🧠 CHẤM CÂU TRẢ LỜI
        if mode == "study" and study_state["quiz_mode"]:
            answer_prompt = f"""
        Câu hỏi:
        {study_state['last_question']}

        Câu trả lời của học sinh:
        {raw_text}

        Hãy:
        - Nhận xét đúng/sai
        - Nếu sai, sửa lại
        - Giải thích NGẮN GỌN, dễ hiểu
        """

            feedback = ollama.chat(
                model="qwen2.5:7b",
                messages=[{"role": "user", "content": answer_prompt}]
            )["message"]["content"].strip()

            # cập nhật điểm
            if "đúng" in feedback.lower():
                score["correct"] += 1
            else:
                score["wrong"] += 1

            # lưu tiến trình
            save_progress(f"Hỏi: {study_state['last_question']}")
            save_progress(f"Trả lời: {raw_text}")
            save_progress(f"Nhận xét: {feedback}")
            save_progress(f"Điểm đúng: {score['correct']} | Sai: {score['wrong']}")

            speak(feedback)

            study_state["quiz_mode"] = False
            study_state["last_question"] = None
            continue

        # 🔕 LỆNH NGỦ (ENGLISH)
        sleep_commands = [
            "go to sleep ai",
            "go to sleep",
            "sleep ai",
            "ngủ đi",
            "tắt đi",
            "im lặng"
        ]

        if any(cmd in raw_text.lower() for cmd in sleep_commands):
            mic_on = False
            wake_mode = True
            last_sleep_time = time.time()
            speak("Tôi sẽ chờ khi bạn gọi.")
            continue

        result = understand_and_fix(raw_text)
        print("🧠 AI:", result)

        if result.startswith("[NOTE]"):
            content = result.replace("[NOTE]", "").strip()
            file = save_note(content)
            save_progress(content)
            print(f"💾 ĐÃ LƯU GHI CHÉP: {file}")
            speak("Tôi đã lưu ghi chép cho bạn.")

        elif result.startswith("[CHAT]"):
            answer = result.replace("[CHAT]", "").strip()
            print("🤖 AI:", answer)
            speak(answer)

    time.sleep(0.2)
