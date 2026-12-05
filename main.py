import os
from fastapi import FastAPI, Request
import requests

app = FastAPI()

DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")

@app.post("/")
async def main(request: Request):
    body = await request.json()
    
    # Алиса присылает пустой запрос для проверки, нужно отвечать сразу
    if "request" not in body:
        return {"response": {"text": "Я на связи.", "end_session": False}, "version": "1.0"}
        
    user_text = body["request"]["original_utterance"]

    # Делаем запрос к DeepSeek
    response = requests.post(
        DEEPSEEK_API_URL,
        headers={"Authorization": f"Bearer {DEEPSEEK_API_KEY}"},
        json={
            "model": "deepseek-chat",
            "messages": [{"role": "user", "content": user_text}],
        }
    )
    
    # Получаем ответ в формате JSON
    response_json = response.json()
    
    # --- ПРОВЕРКА НА ОШИБКУ ---
    if "error" in response_json:
        print(f"API Error: {response_json['error']}")
        return {
            "response": {
                "text": "Прости, у меня сейчас проблемы с связью. Попробуй позже.",
                "end_session": False
            },
            "version": "1.0"
        }
        
    # Если ошибки нет, берем ответ от DeepSeek и обрезаем до лимита Алисы (5000 символов)
    try:
        answer = response_json['choices'][0]['message']['content'][:5000]
    except KeyError:
        # Защита на случай, если структура ответа изменится
        return {
            "response": {"text": "Ошибка в формате ответа.", "end_session": False},
            "version": "1.0"
        }

    # Возвращаем ответ Алисе
    return {
        "response": {
            "text": answer,
            "end_session": False
        },
        "version": "1.0"
    }
