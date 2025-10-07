import os
from orchestration.execution import run_bug_detection_pipeline

def run_entry():
    repo = "https://github.com/Akshay-Gupt-a/Normal-Spring-Boot-Project-For-testing-"
    branch = os.getenv("TARGET_BRANCH", "feature/welcome-message")
    print("Running pipeline on branch:", branch)
    run_bug_detection_pipeline(repo, branch=branch)

