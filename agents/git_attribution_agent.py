from agno.agent import Agent
from agno.models.google import Gemini
from agno.tools.github import GithubTools
from agno.db.mongo import MongoDb
from config import GOOGLE_API_KEY, GITHUB_TOKEN, MONGODB_URL
from agno.exceptions import ModelProviderError
import json

from agents.attribution_helpers import blame_for_file, find_blame_range_for_line

db = MongoDb(db_url=MONGODB_URL)

git_attribution_agent = Agent(
    name="Git Attribution Agent",
    id="git_attribution",
    model=Gemini(id="gemini-2.0-flash", api_key=GOOGLE_API_KEY),
    tools=[GithubTools(access_token=GITHUB_TOKEN)],
    db=db,
    instructions=[
        "You are a Git attribution agent. Identify which commits/authors introduced bugs.",
        "Be concise. Use Git blame when file and line numbers are provided.",
        "Output: Brief markdown + JSON with attributions (file, line, commit, author, date).",
        "If Git blame fails, provide repository owner as fallback."
    ],
    markdown=True
)

def safe_attribution(prompt: str, analysis_info: dict = None, bugs: list = None, repo_url: str = None, branch: str = None) -> dict:
    try:
        # Extract bugs from analysis_info if not provided directly
        if bugs is None and analysis_info:
            bugs = analysis_info.get("bugs", [])
        
        # If we have bugs with file and line info, try to use Git blame
        if bugs and isinstance(bugs, list) and len(bugs) > 0:
            # Extract repo info from parameters, prompt, or use defaults
            if not repo_url:
                if "Repository:" in prompt:
                    repo_part = prompt.split("Repository:")[1].split("\n")[0].strip()
                    if repo_part:
                        repo_url = repo_part
            
            if not branch:
                if "Branch:" in prompt:
                    branch_part = prompt.split("Branch:")[1].split("\n")[0].strip()
                    if branch_part:
                        branch = branch_part
                if not branch:
                    branch = "main"
            
            # Try to get attribution for each bug
            attributions = []
            for bug in bugs:
                if isinstance(bug, dict):
                    file_path = bug.get("file", "")
                    line = bug.get("line")
                    
                    if file_path and line and repo_url:
                        # Parse repo URL to get owner and name
                        try:
                            # Format: https://github.com/owner/repo or owner/repo
                            repo_part = repo_url.replace("https://github.com/", "").replace(".git", "")
                            parts = repo_part.split("/")
                            if len(parts) >= 2:
                                repo_owner = parts[0]
                                repo_name = parts[1]
                                
                                # Try to get blame info
                                try:
                                    blame_ranges = blame_for_file(repo_owner, repo_name, branch, file_path)
                                    if line and isinstance(line, (int, str)):
                                        line_num = int(line) if isinstance(line, str) and line.isdigit() else line
                                        if isinstance(line_num, int):
                                            rng = find_blame_range_for_line(blame_ranges, line_num)
                                            if rng:
                                                attributions.append({
                                                    "file": file_path,
                                                    "line": line_num,
                                                    "commit": rng.get("commit", {}).get("oid", "Unknown"),
                                                    "author": rng.get("commit", {}).get("author", {}).get("name", "Unknown"),
                                                    "date": rng.get("commit", {}).get("committedDate", "Unknown"),
                                                    "description": bug.get("description", "")
                                                })
                                except Exception as e:
                                    print(f"⚠️ Could not get blame for {file_path}:{line}: {e}")
                        except Exception as e:
                            print(f"⚠️ Could not parse repo URL: {e}")
            
            if attributions:
                md = "### Attribution Results\n\n"
                for attr in attributions:
                    md += f"- **{attr['file']}** (line {attr['line']}): Commit `{attr['commit'][:8]}` by **{attr['author']}** on {attr['date']}\n"
                    md += f"  - Bug: {attr['description']}\n\n"
                
                structured = {"attributions": attributions}
                return {
                    "attribution": md,
                    "attribution_info": structured
                }

        # Fallback to AI-based attribution
        resp = git_attribution_agent.run(prompt, stream=False)
        if hasattr(resp, "output_text") and resp.output_text is not None:
            content = resp.output_text.strip()
        elif hasattr(resp, "content") and resp.content is not None:
            content = resp.content.strip()
        else:
            content = str(resp).strip()

        print("DEBUG: raw attribution content:", content)

        structured = {"attributions": []}
        try:
            idx = content.rfind("```json")
            if idx != -1:
                json_blob = content[idx + len("```json"):].strip().rstrip("```").strip()
                parsed = json.loads(json_blob)
                if isinstance(parsed, list):
                    structured = {"attributions": parsed}
                elif isinstance(parsed, dict):
                    structured = parsed
        except Exception as e:
            print("⚠️ Could not parse structured output:", e)
            structured = {"attributions": []}

        return {
            "attribution": content,
            "attribution_info": structured
        }

    except ModelProviderError as e:
        print("⚠️ Error in git_attribution:", e)
        return {"attribution": "*Attribution unavailable*", "attribution_info": {"attributions": []}}
    except Exception as e:
        print("⚠️ Unexpected error in git_attribution:", e)
        return {"attribution": "*Attribution unavailable*", "attribution_info": {"attributions": []}}
