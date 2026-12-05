import os
from fastapi import FastAPI, Request
import requests

app = FastAPI()

DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")

@app.post("/")
async def main(request: Request):
    body = await request.json()
    
    # Защита от пустых запросов (ping)
    if "request" not in body:
        return {"response": {"text": "Я на связи.", "end_session": False}, "version": "1.0"}
        
    user_text = body["request"]["original_utterance"]

    response = requests.post(
        DEEPSEEK_API_URL,
        headers={"Authorization": f"Bearer {DEEPSEEK_API_KEY}"},
        json={
            "model": "deepseek-chat",
            "messages": [{"role": "user", "content": user_text}],
        }
    )
    
    response_json = response.json()
    
    # --- ЗАЩИТА ОТ ОШИБКИ ---
    if "error" in response_json:
        print(f"API Error: {response_json['error']}")
        return {
            "response": {
                "text": "Прости, у меня сейчас проблемы с связью. Попробуй позже.",
                "end_session": False
            },
            "version": "1.0"
        }
        
    try:
        answer = response_json['choices'][0]['message']['content'][:5000]
    except KeyError:
        return {
            "response": {"text": "Ошибка в формате ответа.", "end_session": False},
            "version": "1.0"
        }

    return {
        "version": "1.0",
        "session": body.get("session", {}),
        "response": {
            "end_session": False,
            "text": answer
        }
    }
