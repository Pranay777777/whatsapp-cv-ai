import google.generativeai as genai
import os
from app.config.settings import get_settings

settings = get_settings()
genai.configure(api_key=settings.GEMINI_API_KEY)

print("Available models:")
for model in genai.list_models():
    print(f"- {model.name}")
