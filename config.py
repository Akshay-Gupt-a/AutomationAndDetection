from dotenv import load_dotenv
import os
import requests

load_dotenv()


def _str_to_bool(value: str, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017/bug_detection")

# Slack configuration
SLACK_TOKEN = os.getenv("SLACK_TOKEN")
SLACK_CHANNEL = os.getenv("SLACK_CHANNEL", "#bug-reports")
ENABLE_SLACK = _str_to_bool(os.getenv("ENABLE_SLACK", "false"))

# Jira configuration
JIRA_SERVER_URL = os.getenv("JIRA_SERVER_URL")
JIRA_USERNAME = os.getenv("JIRA_USERNAME")
JIRA_PASSWORD = os.getenv("JIRA_PASSWORD")
JIRA_TOKEN = os.getenv("JIRA_TOKEN")
JIRA_PROJECT_KEY = os.getenv("JIRA_PROJECT_KEY", "BUG")
ENABLE_JIRA = _str_to_bool(os.getenv("ENABLE_JIRA", "false"))

# Pipeline configuration
SINGLE_PASS_MODE = _str_to_bool(os.getenv("SINGLE_PASS_MODE", "true"))

# Email configuration
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_NAME = os.getenv("SENDER_NAME", "Bug Detection System")
SENDER_PASSKEY = os.getenv("SENDER_PASSKEY")  # App password for Gmail
RECEIVER_EMAIL = os.getenv("RECEIVER_EMAIL")

# Repository configuration
REPO_URL = os.getenv("REPO_URL")
TARGET_BRANCH = os.getenv("TARGET_BRANCH", "main")

def verify_gemini_key(api_key: str) -> bool:
    """Verify if Gemini API key is valid"""
    if not api_key:
        return False
    try:
        url = "https://generativelanguage.googleapis.com/v1/models"
        resp = requests.get(url, params={"key": api_key}, timeout=10)
        if resp.status_code != 200:
            print(f"⚠️ Gemini key validation failed: {resp.status_code}")
            return False
        data = resp.json()
        if "error" in data:
            print(f"⚠️ Gemini validation error: {data['error']}")
            return False
        return True
    except Exception as e:
        print(f"⚠️ Error verifying Gemini key: {e}")
        return False

# Warn about missing keys but don't exit
if not GOOGLE_API_KEY:
    print("⚠️ WARNING: GOOGLE_API_KEY is missing. Some features may not work.")
elif not verify_gemini_key(GOOGLE_API_KEY):
    print("⚠️ WARNING: GOOGLE_API_KEY appears to be invalid.")

if not GITHUB_TOKEN:
    print("⚠️ WARNING: GITHUB_TOKEN is missing. GitHub integration will not work.")

# Optional integration checks
# Email configuration check
if not SENDER_EMAIL or not SENDER_PASSKEY or not RECEIVER_EMAIL:
    print("⚠️ WARNING: Email configuration incomplete. Email notifications will be disabled.")
    print("   To enable email, set SENDER_EMAIL, SENDER_PASSKEY, and RECEIVER_EMAIL in .env file")
    print("   For Gmail, create an App Password: https://support.google.com/accounts/answer/185833")
