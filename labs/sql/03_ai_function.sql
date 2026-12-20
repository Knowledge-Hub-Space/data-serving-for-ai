-- Hàm AI trong SQL, tự viết bằng PL/Python. PostgreSQL không có sẵn hàm gọi LLM.
-- Hàm gửi prompt tới Gemini API, ép model trả JSON theo schema, trả về jsonb.
-- Gặp giới hạn số lời gọi mỗi phút thì chờ rồi gọi lại, tối đa 6 lần. Hết hạn mức trong ngày thì trả lỗi ngay.
-- Lỗi không làm hỏng cả câu SQL: hàm trả {"error": "..."} để dòng đó được chạy lại sau.
CREATE EXTENSION IF NOT EXISTS plpython3u;
CREATE SCHEMA IF NOT EXISTS shop_ai;

CREATE OR REPLACE FUNCTION shop_ai.generate(
  prompt text,
  response_schema jsonb,
  model text DEFAULT NULL  -- NULL: dùng biến môi trường GEMINI_MODEL của container
) RETURNS jsonb
LANGUAGE plpython3u
VOLATILE  -- mỗi lần gọi là một lần gọi model, PostgreSQL không được phép tự dùng lại kết quả
AS $$
import json, os, time, requests
use_model = model or os.environ["GEMINI_MODEL"]   # PL/Python không cho gán lại tham số
body = {
    "contents": [{"parts": [{"text": prompt}]}],
    "generationConfig": {
        "temperature": 0,
        "responseMimeType": "application/json",
        "responseSchema": json.loads(response_schema),
        "thinkingConfig": {"thinkingLevel": "low"},
    },
}
# Gemini API giới hạn số lời gọi mỗi phút. Gặp mã 429 thì chờ đúng retryDelay mà API trả về rồi gọi lại.
error = None
for attempt in range(6):
    try:
        r = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{use_model}:generateContent",
            headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]},
            json=body, timeout=60)
        if r.status_code == 429:
            details = r.json()["error"].get("details", [])
            quotas = [v.get("quotaId", "") for d in details for v in d.get("violations", [])]
            if any("PerDay" in q for q in quotas):
                # Hết hạn mức trong ngày: chờ cũng vô ích. Trả lỗi ngay, dòng này được chạy lại vào hôm sau.
                return json.dumps({"error": "429 hết hạn mức trong ngày: " + ", ".join(quotas)})
            delay = next((d["retryDelay"] for d in details if "retryDelay" in d), "10s")
            time.sleep(min(float(delay.rstrip("s")), 60) + 1)   # giới hạn mỗi phút: chờ rồi gọi lại
            error = "429 quá giới hạn số lời gọi mỗi phút"
            continue
        r.raise_for_status()
        return r.json()["candidates"][0]["content"]["parts"][0]["text"]  # chuỗi JSON, PostgreSQL tự đổi sang jsonb
    except Exception as e:
        error = str(e)
return json.dumps({"error": error[:300]})
$$;
