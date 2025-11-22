# Jira Integration Agent
from config import (
    GOOGLE_API_KEY,
    MONGODB_URL,
    JIRA_SERVER_URL,
    JIRA_USERNAME,
    JIRA_PASSWORD,
    JIRA_TOKEN,
    JIRA_PROJECT_KEY,
    ENABLE_JIRA,
)
from agno.agent import Agent
from agno.models.google import Gemini
from agno.tools.jira import JiraTools
from agno.db.mongo import MongoDb
from agno.exceptions import ModelProviderError

db = MongoDb(db_url=MONGODB_URL)

# Initialize JiraTools with configuration from env
jira_tools = None
if ENABLE_JIRA and JIRA_SERVER_URL:
    try:
        if JIRA_TOKEN:
            jira_tools = JiraTools(server_url=JIRA_SERVER_URL, token=JIRA_TOKEN)
        elif JIRA_USERNAME and JIRA_PASSWORD:
            jira_tools = JiraTools(
                server_url=JIRA_SERVER_URL,
                username=JIRA_USERNAME,
                password=JIRA_PASSWORD
            )
        else:
            print("⚠️ WARNING: Jira credentials not provided")
    except Exception as e:
        print(f"⚠️ WARNING: Failed to initialize Jira tools: {e}")
elif ENABLE_JIRA:
    print("⚠️ WARNING: JIRA_SERVER_URL not set. Jira integration will be disabled.")

jira_agent = Agent(
    name="Jira Integration Agent",
    id="jira_integrator",
    model=Gemini(id="gemini-2.0-flash", api_key=GOOGLE_API_KEY) if GOOGLE_API_KEY else None,
    tools=[jira_tools] if jira_tools else [],
    db=db,
    instructions=[
        "Create Jira issues for detected bugs",
        "Format issues with clear descriptions, steps to reproduce, and suggested fixes",
        "Assign issues to appropriate team members",
        "Add comments and updates to existing issues",
        "Search for similar issues before creating new ones"
    ],
    markdown=True
)

def create_jira_issue(summary: str, description: str, issue_type: str = "Bug", priority: str = "Medium") -> dict:
    """Create a Jira issue for a bug using the agent"""
    if not jira_tools:
        return {"status": "error", "message": "Jira configuration not set up"}
    
    try:
        result = jira_agent.run(
            f"Create a Jira issue in project {JIRA_PROJECT_KEY} with:\n\n"
            f"Summary: {summary}\n"
            f"Description: {description}\n"
            f"Type: {issue_type}\n"
            f"Priority: {priority}",
            stream=False
        )
        return {"status": "success", "message": "Jira issue created successfully"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

def create_jira_issue_direct(summary: str, description: str, issue_type: str = "Bug", priority: str = "Medium") -> dict:
    """Directly create Jira issue without agent"""
    if not jira_tools:
        return {"status": "error", "message": "Jira configuration not set up"}
    
    try:
        # JiraTools.create_issue signature: (project_key, summary, description, issuetype)
        result_str = jira_tools.create_issue(
            project_key=JIRA_PROJECT_KEY,
            summary=summary,
            description=description,
            issuetype=issue_type
        )
        import json
        result = json.loads(result_str) if isinstance(result_str, str) else result_str
        if "error" in result:
            return {"status": "error", "message": result["error"]}
        return {"status": "success", "message": "Jira issue created successfully", "issue_key": result.get("key"), "url": result.get("url")}
    except Exception as e:
        return {"status": "error", "message": str(e)}

