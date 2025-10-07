from agno.team import Team
from agno.models.google import Gemini
from agno.tools.github import GithubTools
from agno.tools.reasoning import ReasoningTools
from agno.db.mongo import MongoDb
from agents.code_analyzer import safe_analyze
from agents.fix_suggestion_agent import safe_suggest
from agents.git_attribution_agent import safe_attribution
from agents.report_generator import safe_report
from config import GOOGLE_API_KEY, GITHUB_TOKEN, MONGODB_URL

db = MongoDb(db_url=MONGODB_URL)

def make_team():
    # This team is more of a wrapper: we will call safe_xxx functions rather than members
    return Team(
        name="Bug Detection Team",
        id="bug_detection",
        model=Gemini(id="gemini-2.0-flash", api_key=GOOGLE_API_KEY),
        tools=[GithubTools(access_token=GITHUB_TOKEN), ReasoningTools()],
        db=db,
        session_state={},
        members=[],
        instructions=[
            "Coordinates code analysis, attribution, fix suggestion, and reporting."
        ],
        markdown=True
    )
