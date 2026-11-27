import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

models = ["gemini-3.5-flash", "gemini-2.5-flash", "gemini-3.7-flash", "gemini-flash-latest"]

for model in models:
    try:
        response = client.models.generate_content(
            model=model,
            contents="Say hello in Arabic and English in one short line.",
        )
        print("Model used:", model)
        print(response.text)
        break
    except Exception as e:
        print(model, "is busy, trying the next one...")