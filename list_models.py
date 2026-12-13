"""Lists Gemini models visible to your API key. Run: python list_models.py"""
import os
from dotenv import load_dotenv
load_dotenv()
from google import genai

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY", ""))
for m in client.models.list():
    if "generateContent" in (getattr(m, "supported_actions", None) or []):
        print(m.name.replace("models/", ""))
print("\nPick a Flash-type model and confirm its free-tier limits at https://ai.google.dev/gemini-api/docs/rate-limits")
