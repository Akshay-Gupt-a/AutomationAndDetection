# orchestration/execution.py

from config import GITHUB_TOKEN
from agents.bug_detection_team import make_bug_detection_workflow

def run_bug_detection_pipeline(repo_url: str, branch: str = "main"):
    print(f"🔍 Starting Bug Detection Pipeline on {repo_url} (branch: {branch})\n")

    workflow = make_bug_detection_workflow(repo_url=repo_url, branch=branch)

    initial_context = {
        "repo_url": repo_url,
        "branch": branch,
    }

    # Run the workflow
    result = workflow.run(initial_context)

    # Print the result via the helper method
    workflow.print_response(input=initial_context, markdown=True)

    print("✅ Pipeline done.")
    # If you need access to structured output, you can inspect result.content or result.data
    try:
        # If result has attribute `.content` or similar
        print("Final report output:", result.content)
    except AttributeError:
        print("Final report output could not be accessed via `result.content`.")
