from dotenv import load_dotenv
import os

load_dotenv()
print("DEBUG: GOOGLE_API_KEY =", os.getenv("GOOGLE_API_KEY"))

from agents.report_generator import safe_report

prompt = "Generate a short bug report for code with null pointer bug."
print("Report: ", safe_report(prompt))
