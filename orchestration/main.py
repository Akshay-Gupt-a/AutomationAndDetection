# orchestration/main.py
import os
from dotenv import load_dotenv
from orchestration.execution import run_bug_detection_pipeline

def run_entry():
    load_dotenv()
    repo = os.getenv("REPO_URL")
    if not repo:
        raise ValueError("REPO_URL env var not set")
    branch = os.getenv("TARGET_BRANCH", "main")
    print("Running pipeline on branch:", branch)
    run_bug_detection_pipeline(repo, branch=branch)

if __name__ == "__main__":
    run_entry()
