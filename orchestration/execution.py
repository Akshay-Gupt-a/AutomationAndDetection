from agents.code_analyzer import safe_analyze
from agents.git_attribution_agent import safe_attribution
from agents.fix_suggestion_agent import safe_suggest
from agents.report_generator import safe_report
from config import GITHUB_TOKEN  # wherever you load it
from agno.tools.github import GithubTools
github_tool = GithubTools(access_token=GITHUB_TOKEN)
def run_bug_detection_pipeline(repo_url: str, branch: str = "main"):
    print(f"🔍 Starting Bug Detection Pipeline on {repo_url} (branch: {branch})\n")

    base_prompt = f"Repository: {repo_url}\nBranch: {branch}\n\n"

    print("=== Analysis ===")
    analysis = safe_analyze(base_prompt + "Please analyze the code for bugs and vulnerabilities.")
    print(analysis, "\n")

    print("=== Attribution ===")
    attribution = safe_attribution(base_prompt + "Given the analysis, which commit(s) or authors are likely responsible?")
    print(attribution, "\n")

    print("=== Fix Suggestions ===")
    fixes = safe_suggest(base_prompt + "Based on the analysis, propose fixes and best practices.")
    print(fixes, "\n")

    print("=== Final Report ===")
    report = safe_report(base_prompt + "Produce a combined bug report incorporating analysis, attribution, fixes.")
    print(report, "\n")

    print("✅ Pipeline done.")
