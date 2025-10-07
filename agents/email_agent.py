# 7. Email Reporting Agent
from config import GITHUB_TOKEN, GOOGLE_API_KEY, MONGODB_URL
from agno.agent import Agent
from agno.models.google import Gemini
from agno.tools.email import EmailTools
from agno.db.mongo import MongoDb
from dotenv import load_dotenv
import os
import smtplib
from email.mime.text import MIMEText
GOOGLE_API_KEY= os.getenv("GOOGLE_API_KEY")

# receiver_email = "<receiver_email>"
# sender_email = "<sender_email>"
# sender_name = "<sender_name>"
# sender_passkey = "<sender_passkey>"

# agent = Agent(
#     tools=[
#         EmailTools(
#             receiver_email=receiver_email,
#             sender_email=sender_email,
#             sender_name=sender_name,
#             sender_passkey=sender_passkey,
#         )
#     ]
# )


db = MongoDb(db_url = "mongodb://localhost:27017",)
email_agent = Agent(
    name="Email Reporting Agent", 
    id="email_reporter",
    model=Gemini(id="gemini-2.0-flash", api_key=GOOGLE_API_KEY),
    tools=[EmailTools()],
    db=db,
    instructions=[
        "Send detailed bug reports via email to managers and stakeholders",
        "Create weekly and monthly summary reports with trends and metrics", 
        "Format emails with executive summaries and technical details",
        "Include charts, graphs, and visual representations of bug data",
        "Customize email content based on recipient role and interests",
        "Provide actionable recommendations and next steps"
    ]
)