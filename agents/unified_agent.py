from agno.agent import Agent
from agno.models.google import Gemini
from agno.tools.github import GithubTools
from agno.db.mongo import MongoDb
from agno.exceptions import ModelProviderError
from config import GOOGLE_API_KEY, GITHUB_TOKEN, MONGODB_URL
import json

db = MongoDb(db_url=MONGODB_URL)

unified_agent = Agent(
    name="Unified Bug Agent",
    id="unified_bug_agent",
    model=Gemini(id="gemini-2.0-flash", api_key=GOOGLE_API_KEY),
    tools=[GithubTools(access_token=GITHUB_TOKEN)],
    db=db,
    instructions=[
        "You are a senior code reviewer.",
        "When given a repository URL and branch, inspect the code for bugs, attribute responsibility, suggest fixes, and produce a final report.",
        "Always return a SINGLE JSON object with the following keys: analysis, bugs, attribution, attributions, fixes, report, report_summary, next_steps.",
        "bugs must be a list of dicts with file, line, description.",
        "attributions must be a list of dicts with file, line, author, commit, date, description.",
        "report should be markdown. report_summary must be short string. next_steps is a list of action items.",
        "Be concise and precise."
    ],
    markdown=True
)


def _default_payload():
    return {
        "analysis": "",
        "bugs": [],
        "attribution": "",
        "attributions": [],
        "fixes": "",
        "report": "",
        "report_summary": "",
        "next_steps": []
    }


def _parse_unified_response(content: str) -> dict:
    data = _default_payload()
    try:
        idx = content.rfind("```json")
        json_blob = None
        if idx != -1:
            json_blob = content[idx + len("```json"):].strip().rstrip("```").strip()
        else:
            brace_idx = content.find("{")
            if brace_idx != -1:
                json_blob = content[brace_idx:]
        if json_blob:
            parsed = json.loads(json_blob)
            if isinstance(parsed, dict):
                data.update(parsed)
    except Exception as e:
        print(f"⚠️ Unified JSON parse failed: {e}")
    finally:
        if not isinstance(data.get("bugs"), list):
            data["bugs"] = []
        if not isinstance(data.get("attributions"), list):
            data["attributions"] = []
        if not isinstance(data.get("next_steps"), list):
            data["next_steps"] = []
        if not isinstance(data.get("analysis_info"), dict):
            data["analysis_info"] = {"bugs": data["bugs"]}
        if not isinstance(data.get("attribution_info"), dict):
            data["attribution_info"] = {"attributions": data["attributions"]}
        if not isinstance(data.get("fixes_info"), dict):
            data["fixes_info"] = {"suggestions": data["next_steps"]}
        if not isinstance(data.get("report_info"), dict):
            data["report_info"] = {
                "report_summary": data.get("report_summary", ""),
                "responsible_authors": [a.get("author") for a in data["attributions"] if isinstance(a, dict) and a.get("author")],
                "next_steps": data.get("next_steps", []),
            }
        return data


def safe_unified_run(repo_url: str, branch: str) -> dict:
    prompt = (
        "Perform a complete bug detection review.\n"
        f"Repository: {repo_url}\n"
        f"Branch: {branch}\n\n"
        "Return results in JSON matching this schema:\n"
        "{\n"
        '  "analysis": "markdown summary",\n'
        '  "bugs": [{"file": "...", "line": 0, "description": "..."}],\n'
        '  "attribution": "markdown describing responsible developers",\n'
        '  "attributions": [{"file": "...", "line": 0, "author": "...", "commit": "...", "date": "...", "description": "..."}],\n'
        '  "fixes": "markdown fix recommendations",\n'
        '  "report": "markdown final report",\n'
        '  "report_summary": "short summary string",\n'
        '  "next_steps": ["..."]\n'
        "}\n"
        "Keep responses concise and actionable."
    )
    try:
        resp = unified_agent.run(prompt, stream=False)
        if hasattr(resp, "output_text") and resp.output_text is not None:
            content = resp.output_text.strip()
        elif hasattr(resp, "content") and resp.content is not None:
            content = resp.content.strip()
        else:
            content = str(resp).strip()

        structured = _parse_unified_response(content)
        structured.setdefault("analysis", content)

        snapshot_fields = [
            "analysis",
            "analysis_info",
            "bugs",
            "attribution",
            "attribution_info",
            "fixes",
            "fixes_info",
            "report",
            "report_info",
            "report_summary",
            "next_steps",
            "attributions",
        ]
        snapshot = {k: structured.get(k) for k in snapshot_fields}
        structured["unified_payload"] = snapshot
        return structured
    except ModelProviderError as e:
        print("⚠️ Error in unified agent:", e)
        return _default_payload()
    except Exception as e:
        print("⚠️ Unexpected error in unified agent:", e)
        return _default_payload()

