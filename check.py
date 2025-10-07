import requests
import os
from dotenv import load_dotenv

load_dotenv()
key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
resp = requests.get("https://generativelanguage.googleapis.com/v1/models", params={"key": key})
print(resp.status_code, resp.text)
