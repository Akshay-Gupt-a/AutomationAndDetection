from config import GITHUB_TOKEN, GOOGLE_API_KEY, MONGODB_URL
from agno.agent import Agent
from agno.models.google import Gemini
from agno.tools.github import GithubTools
from agno.db.mongo import MongoDb
from config import GOOGLE_API_KEY, MONGODB_URL

db = MongoDb(db_url=MONGODB_URL)

cicd_agent = Agent(
    name="CI/CD Integration Agent",
    id="cicd_integrator",
    model=Gemini(id="gemini-2.0-flash", api_key=GOOGLE_API_KEY),
    tools=[GithubTools(access_token=GITHUB_TOKEN)],
    db=db,
    instructions=[
        "Integrate with CI/CD (e.g., GitHub Actions).",
        "Trigger analysis on pull requests or merges.",
        "Print CI/CD status updates to console."
    ]
)
