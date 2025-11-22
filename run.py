from dotenv import load_dotenv
import os

load_dotenv()

print("DEBUG: GOOGLE_API_KEY", os.getenv("GOOGLE_API_KEY"))
print("DEBUG: GITHUB_TOKEN", os.getenv("GITHUB_TOKEN"))

from orchestration.main import run_entry

if __name__ == "__main__":
    run_entry()
