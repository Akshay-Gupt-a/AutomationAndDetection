from config import GOOGLE_API_KEY
from google import genai
from google.genai import types
from google.genai.errors import ApiError

# configure the client
genai.configure(api_key=GOOGLE_API_KEY)

def generate_text(prompt: str) -> str:
    try:
        resp = genai.models.generate_content(
            model="gemini-2.0-flash",
            contents=[{"parts": [{"text": prompt}]}],
            config=types.GenerateContentConfig(temperature=0.7),
        )
        # `resp` may have different structure
        if hasattr(resp, "text"):
            return resp.text
        if hasattr(resp, "content"):
            return resp.content
        return str(resp)
    except ApiError as e:
        print("⚠️ Gemini ApiError:", e)
        return "[Gemini error]"
    except Exception as e:
        print("⚠️ Unexpected gemini_client error:", e)
        return "[Error]"
