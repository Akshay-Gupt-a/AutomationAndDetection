from agno.agent import Agent
from agno.models.google import Gemini
from agno.tools.github import GithubTools
from agno.db.mongo import MongoDb
from config import GOOGLE_API_KEY, GITHUB_TOKEN, MONGODB_URL
from agno.exceptions import ModelProviderError
import json

db = MongoDb(db_url=MONGODB_URL)

fix_suggestion_agent = Agent(
    name="Fix Suggestion Agent",
    id="fix_suggester",
    model=Gemini(id="gemini-2.0-flash", api_key=GOOGLE_API_KEY),
    tools=[GithubTools(access_token=GITHUB_TOKEN)],
    db=db,
    instructions=[
        "You are a fix suggestion agent. Provide concrete, actionable fixes for each bug.",
        "Be precise and concise. Focus on specific code changes.",
        "Output: Brief markdown + JSON array with fixes (file, line, fix_description, rationale).",
        "Each fix should be specific and implementable. Keep rationale under 50 words."
    ],
    markdown=True
)

def safe_suggest(prompt: str) -> dict:
    try:
        resp = fix_suggestion_agent.run(prompt, stream=False)
        if hasattr(resp, "output_text") and resp.output_text is not None:
            content = resp.output_text.strip()
        elif hasattr(resp, "content") and resp.content is not None:
            content = resp.content.strip()
        else:
            content = str(resp).strip()

        print("DEBUG: raw fix suggestion content:", content)

        structured = {"suggestions": []}
        try:
            # Try to find JSON in the content
            idx = content.rfind("```json")
            if idx != -1:
                json_blob = content[idx + len("```json"):].strip().rstrip("```").strip()
                # Handle case where there might be extra content after JSON
                # Find the first complete JSON object/array
                try:
                    parsed = json.loads(json_blob)
                    if isinstance(parsed, list):
                        structured = {"suggestions": parsed}
                    elif isinstance(parsed, dict):
                        structured = parsed if "suggestions" in parsed else {"suggestions": [parsed]}
                except json.JSONDecodeError:
                    # Try to find the JSON part more carefully
                    # Look for the first { or [ and match brackets
                    start_char = None
                    start_idx = -1
                    for i, char in enumerate(json_blob):
                        if char in ['{', '[']:
                            start_char = char
                            start_idx = i
                            break
                    
                    if start_char and start_idx != -1:
                        end_char = '}' if start_char == '{' else ']'
                        depth = 0
                        end_idx = -1
                        for i in range(start_idx, len(json_blob)):
                            if json_blob[i] == start_char:
                                depth += 1
                            elif json_blob[i] == end_char:
                                depth -= 1
                                if depth == 0:
                                    end_idx = i
                                    break
                        
                        if end_idx != -1:
                            json_str = json_blob[start_idx:end_idx + 1]
                            parsed = json.loads(json_str)
                            if isinstance(parsed, list):
                                structured = {"suggestions": parsed}
                            elif isinstance(parsed, dict):
                                structured = parsed if "suggestions" in parsed else {"suggestions": [parsed]}
            else:
                # Try to find JSON object directly
                try:
                    start_idx = content.find("[")
                    end_idx = content.rfind("]")
                    if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
                        json_str = content[start_idx:end_idx + 1]
                        parsed = json.loads(json_str)
                        if isinstance(parsed, list):
                            structured = {"suggestions": parsed}
                except:
                    pass
        except Exception as e:
            print("⚠️ Could not parse structured output:", e)
            structured = {"suggestions": []}

        return {
            "fixes": content,
            "fixes_info": structured
        }

    except ModelProviderError as e:
        print("⚠️ Error in fix_suggestion_agent:", e)
        return {"fixes": "*Fix suggestions unavailable*", "fixes_info": {"suggestions": []}}
    except Exception as e:
        print("⚠️ Unexpected error in fix_suggestion_agent:", e)
        return {"fixes": "*Fix suggestions unavailable*", "fixes_info": {"suggestions": []}}
