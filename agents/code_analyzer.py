from agno.agent import Agent
from agno.models.google import Gemini
from agno.tools.github import GithubTools
from agno.db.mongo import MongoDb
from config import GOOGLE_API_KEY, GITHUB_TOKEN, MONGODB_URL
from agno.exceptions import ModelProviderError

db = MongoDb(db_url=MONGODB_URL)

code_analyzer = Agent(
    name="Code Analyzer",
    id="code_analyzer",
    model=Gemini(id="gemini-2.0-flash", api_key=GOOGLE_API_KEY),
    tools=[GithubTools(access_token=GITHUB_TOKEN)],
    db=db,
    instructions=[
        "You are a code analysis agent. Given a repository URL and branch, analyze code for bugs, vulnerabilities, and code smells. Output in markdown."
    ],
    markdown=True
)

def safe_analyze(prompt: str) -> str:
    try:
        resp = code_analyzer.run(prompt, stream=False)
        if hasattr(resp, "output_text") and resp.output_text is not None:
            return resp.output_text.strip()
        elif hasattr(resp, "content") and resp.content is not None:
            return resp.content.strip()
        else:
            return str(resp).strip()
    except ModelProviderError as e:
        print("⚠️ Error in code_analyzer:", e)
        return "*Analysis unavailable*"
    except Exception as e:
        print("⚠️ Unexpected error in code_analyzer:", e)
        return "*Analysis unavailable*"
