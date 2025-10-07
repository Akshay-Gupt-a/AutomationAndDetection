from agno.agent import Agent
from agno.models.google import Gemini
from agno.tools.github import GithubTools
from agno.db.mongo import MongoDb
from config import GOOGLE_API_KEY, GITHUB_TOKEN, MONGODB_URL
from agno.exceptions import ModelProviderError

db = MongoDb(db_url=MONGODB_URL)

fix_suggestion_agent = Agent(
    name="Fix Suggestion Agent",
    id="fix_suggester",
    model=Gemini(id="gemini-2.0-flash", api_key=GOOGLE_API_KEY),
    tools=[GithubTools(access_token=GITHUB_TOKEN)],
    db=db,
    instructions=[
        "You are a fix suggestion agent. Given a bug description or analysis, suggest concrete code fixes, best practices, and reasoning. Output in markdown."
    ],
    markdown=True
)

def safe_suggest(prompt: str) -> str:
    try:
        resp = fix_suggestion_agent.run(prompt, stream=False)
        if hasattr(resp, "output_text") and resp.output_text is not None:
            return resp.output_text.strip()
        elif hasattr(resp, "content") and resp.content is not None:
            return resp.content.strip()
        else:
            return str(resp).strip()
    except ModelProviderError as e:
        print("⚠️ Error in fix_suggestion_agent:", e)
        return "*Fix suggestions unavailable*"
    except Exception as e:
        print("⚠️ Unexpected error in fix_suggestion_agent:", e)
        return "*Fix suggestions unavailable*"
