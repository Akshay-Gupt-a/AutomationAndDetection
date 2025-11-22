# Slack Notification Agent
from config import GOOGLE_API_KEY, MONGODB_URL, SLACK_TOKEN, SLACK_CHANNEL, ENABLE_SLACK
from agno.agent import Agent
from agno.models.google import Gemini
from agno.tools.slack import SlackTools
from agno.db.mongo import MongoDb
from agno.exceptions import ModelProviderError

db = MongoDb(db_url=MONGODB_URL)

# Initialize SlackTools with configuration from env
slack_tools = None
if ENABLE_SLACK and SLACK_TOKEN:
    try:
        slack_tools = SlackTools(token=SLACK_TOKEN)
    except Exception as e:
        print(f"⚠️ WARNING: Failed to initialize Slack tools: {e}")
elif ENABLE_SLACK:
    pass

slack_agent = Agent(
    name="Slack Notification Agent",
    id="slack_notifier",
    model=Gemini(id="gemini-2.0-flash", api_key=GOOGLE_API_KEY) if GOOGLE_API_KEY else None,
    tools=[slack_tools] if slack_tools else [],
    db=db,
    instructions=[
        "Send bug reports to Slack channels",
        "Format messages with clear sections and markdown",
        "Include bug severity, affected files, and suggested fixes",
        "Tag relevant team members when appropriate",
        "Create summary reports for managers"
    ],
    markdown=True
)

def send_slack_report(channel: str, message: str) -> dict:
    """Send bug report to Slack channel"""
    if not slack_tools:
        return {"status": "error", "message": "Slack configuration not set up"}
    
    try:
        channel_to_use = channel or SLACK_CHANNEL
        result = slack_agent.run(
            f"Send a message to Slack channel {channel_to_use} with the following content:\n\n{message}",
            stream=False
        )
        return {"status": "success", "message": "Slack message sent successfully"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

def send_slack_message_direct(channel: str, message: str) -> dict:
    """Directly send message to Slack without agent"""
    if not slack_tools:
        return {"status": "error", "message": "Slack configuration not set up"}
    
    try:
        channel_to_use = channel or SLACK_CHANNEL
        result = slack_tools.send_message(channel=channel_to_use, text=message)
        return {"status": "success", "message": "Slack message sent successfully", "result": result}
    except Exception as e:
        return {"status": "error", "message": str(e)}

