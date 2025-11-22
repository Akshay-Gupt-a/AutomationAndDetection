from agno.agent import Agent
from agno.models.google import Gemini
from agno.db.mongo import MongoDb
from config import GOOGLE_API_KEY, MONGODB_URL
from agno.exceptions import ModelProviderError
import json

db = MongoDb(db_url=MONGODB_URL)

report_generator = Agent(
    name="Report Generator",
    id="report_generator",
    model=Gemini(id="gemini-2.0-flash", api_key=GOOGLE_API_KEY),
    db=db,
    instructions=[
        "You are a reporting agent. Create a concise, professional bug report.",
        "Include: summary, bug list with files/lines, responsible authors, and fixes.",
        "Be precise. No fluff. Focus on actionable information.",
        "Output: Clean markdown report + JSON with summary, bug_count, authors, next_steps."
    ],
    markdown=True
)

def safe_report(prompt: str) -> dict:
    try:
        resp = report_generator.run(prompt, stream=False)
        if hasattr(resp, "output_text") and resp.output_text is not None:
            content = resp.output_text.strip()
        elif hasattr(resp, "content") and resp.content is not None:
            content = resp.content.strip()
        else:
            content = str(resp).strip()

        print("DEBUG: raw report content:", content)

        structured = {"report_summary": "", "key_bug_count": 0, "responsible_authors": [], "next_steps": []}
        try:
            idx = content.rfind("```json")
            if idx != -1:
                json_blob = content[idx + len("```json"):].strip().rstrip("```").strip()
                # Handle case where JSON might be followed by other content
                try:
                    parsed = json.loads(json_blob)
                    if isinstance(parsed, dict):
                        structured = parsed
                except json.JSONDecodeError:
                    # Try to extract just the JSON object
                    start_idx = json_blob.find("{")
                    end_idx = json_blob.rfind("}")
                    if start_idx != -1 and end_idx != -1:
                        json_str = json_blob[start_idx:end_idx + 1]
                        parsed = json.loads(json_str)
                        if isinstance(parsed, dict):
                            structured = parsed
            else:
                # Try to find JSON object in content
                try:
                    start_idx = content.find("{")
                    end_idx = content.rfind("}")
                    if start_idx != -1 and end_idx != -1:
                        json_str = content[start_idx:end_idx + 1]
                        parsed = json.loads(json_str)
                        if isinstance(parsed, dict):
                            structured = parsed
                except:
                    pass
        except Exception as e:
            print("⚠️ Could not parse structured output:", e)
            structured = {"report_summary": "", "key_bug_count": 0, "responsible_authors": [], "next_steps": []}

        return {
            "report": content,
            "report_info": structured
        }

    except ModelProviderError as e:
        print("⚠️ Error in report_generator:", e)
        return {"report": "*Report unavailable*", "report_info": {"report_summary": "", "key_bug_count": 0, "responsible_authors": [], "next_steps": []}}
    except Exception as e:
        print("⚠️ Unexpected error in report_generator:", e)
        return {"report": "*Report unavailable*", "report_info": {"report_summary": "", "key_bug_count": 0, "responsible_authors": [], "next_steps": []}}
