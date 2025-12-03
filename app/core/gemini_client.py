import google.generativeai as genai
from app.core.config import settings

genai.configure(api_key=settings.GEMINI_API_KEY)

def generate_ai_reply(prompt: str):
    try:
        model = genai.GenerativeModel(settings.MODEL_NAME)
        resp = model.generate_content(prompt)
        return resp.text
    except Exception as e:
        return f"[AI Error] {str(e)}"