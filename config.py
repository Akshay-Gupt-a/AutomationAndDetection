from dotenv import load_dotenv
import os
import sys
import requests

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017/bug_detection")

# Basic sanity check
if not GOOGLE_API_KEY:
    print("⚠️ GOOGLE_API_KEY is missing")
    sys.exit(1)
if not GITHUB_TOKEN:
    print("⚠️ GITHUB_TOKEN is missing")
    sys.exit(1)

def verify_gemini_key(api_key: str) -> bool:
    url = "https://generativelanguage.googleapis.com/v1/models"
    resp = requests.get(url, params={"key": api_key})
    if resp.status_code != 200:
        print("Gemini key validation failed:", resp.status_code, resp.text)
        return False
    data = resp.json()
    if "error" in data:
        print("Gemini validation error:", data["error"])
        return False
    print("✅ Gemini key is valid")
    return True

# Optional: Immediately verify
if not verify_gemini_key(GOOGLE_API_KEY):
    print("❌ Gemini key seems invalid. Exiting.")
    sys.exit(1)
