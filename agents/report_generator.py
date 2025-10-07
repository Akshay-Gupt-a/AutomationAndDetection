from agno.agent import Agent
from agno.models.google import Gemini
from agno.db.mongo import MongoDb
from config import GOOGLE_API_KEY, MONGODB_URL
from agno.exceptions import ModelProviderError

db = MongoDb(db_url=MONGODB_URL)

report_generator = Agent(
    name="Report Generator",
    id="report_generator",
    model=Gemini(id="gemini-2.0-flash", api_key=GOOGLE_API_KEY),
    tools=[],
    db=db,
    instructions=[
        "You are a reporting agent. Combine analysis, attribution, fix suggestions, and produce a clean final report in markdown."
    ],
    markdown=True
)

def safe_report(prompt: str) -> str:
    try:
        resp = report_generator.run(prompt, stream=False)
        if hasattr(resp, "output_text") and resp.output_text is not None:
            return resp.output_text.strip()
        elif hasattr(resp, "content") and resp.content is not None:
            return resp.content.strip()
        else:
            return str(resp).strip()
    except ModelProviderError as e:
        print("⚠️ Error in report_generator:", e)
        return "*Report unavailable*"
    except Exception as e:
        print("⚠️ Unexpected error in report_generator:", e)
        return "*Report unavailable*"
