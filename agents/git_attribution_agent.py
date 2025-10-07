from agno.agent import Agent
from agno.models.google import Gemini
from agno.tools.github import GithubTools
from agno.db.mongo import MongoDb
from config import GOOGLE_API_KEY, GITHUB_TOKEN, MONGODB_URL
from agno.exceptions import ModelProviderError

from agents.attribution_helpers import blame_for_file, find_blame_range_for_line

db = MongoDb(db_url=MONGODB_URL)

git_attribution_agent = Agent(
    name="Git Attribution Agent",
    id="git_attribution",
    model=Gemini(id="gemini-2.0-flash", api_key=GOOGLE_API_KEY),
    tools=[GithubTools(access_token=GITHUB_TOKEN)],
    db=db,
    instructions=[
        "You are a Git attribution agent. Given a repository, branch, and bug analysis, identify which commit(s) or author(s) likely introduced the problematic lines using git blame (GraphQL) logic. Output in markdown. Use the blame API."
    ],
    markdown=True
)

def safe_attribution(prompt: str, analysis_info: dict = None) -> str:
    """
    `analysis_info` is a dict you pass in containing something like:
      { "file_line_map": { "src/Main.java": [45, 50], ... },
        "repo_owner": "...", "repo_name": "...", "branch": "main" }
    If analysis_info is omitted, fallback to default prompt-based behavior.
    """
    # First, attempt structured attribution if analysis_info provided
    if analysis_info:
        try:
            repo_owner = analysis_info.get("repo_owner")
            repo_name = analysis_info.get("repo_name")
            branch = analysis_info.get("branch")
            file_line_map = analysis_info.get("file_line_map", {})

            results = []
            for file_path, line_nums in file_line_map.items():
                blame_ranges = blame_for_file(repo_owner, repo_name, branch, file_path)
                for ln in line_nums:
                    rng = find_blame_range_for_line(blame_ranges, ln)
                    if rng:
                        commit = rng["commit"]["oid"]
                        auth = rng["commit"]["author"]["name"]
                        date = rng["commit"]["committedDate"]
                        results.append({
                            "file": file_path,
                            "line": ln,
                            "commit": commit,
                            "author": auth,
                            "date": date
                        })
            if results:
                md = "### Attribution Results\n\n"
                for r in results:
                    md += f"- File **{r['file']}**, line {r['line']} → commit `{r['commit']}` by **{r['author']}** on {r['date']}\n"
                return md
            # else fall back
        except Exception as e:
            # you might log error, but do not crash
            pass

    # Fallback: if analysis_info not provided, delegate to agent model prompt
    try:
        resp = git_attribution_agent.run(prompt, stream=False)
        if hasattr(resp, "output_text") and resp.output_text is not None:
            return resp.output_text.strip()
        elif hasattr(resp, "content") and resp.content is not None:
            return resp.content.strip()
        else:
            return str(resp).strip()
    except ModelProviderError as e:
        print("⚠️ Error in git_attribution:", e)
        return "*Attribution unavailable*"
    except Exception as e:
        print("⚠️ Unexpected error in git_attribution:", e)
        return "*Attribution unavailable*"
