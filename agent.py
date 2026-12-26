import json
import os
import time
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types, errors

env_path = Path(__file__).parent / ".env"
load_dotenv(env_path, override=True, encoding="utf-8-sig")

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError(f"GEMINI_API_KEY not found. Please check this file: {env_path}")

client = genai.Client(
    api_key=api_key,
    http_options={"api_version": "v1beta", "timeout": 30000},
)

MODELS = [
    "gemini-flash-lite-latest",
    "gemini-flash-latest",
    "gemini-3.1-flash-lite",
]

PROMPT = """Identify the civic problem in this photo. Return only JSON:
{"type": "pothole" | "garbage" | "streetlight" | "other",
 "severity": "low" | "medium" | "high",
 "description": "2 sentences in formal, professional English"}
Describe only what is visible in the photo."""

def analyze_photo(image_bytes, mime_type):
    last_error = None
    for wait in (0, 5, 10):  # 3 rounds, beech mein rukkar
        time.sleep(wait)
        for model in MODELS:
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=[
                        types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
                        PROMPT,
                    ],
                    config=types.GenerateContentConfig(response_mime_type="application/json"),
                )
                return json.loads(response.text)
            except Exception as e:
                print(model, "failed:", e)
                last_error = e
    raise last_error