# agents/bug_detection_team.py

from agno.team import Team
from agno.workflow import Step, Workflow
from agno.workflow.step import StepInput, StepOutput
from agno.models.google import Gemini
from agno.tools.github import GithubTools
from agno.tools.reasoning import ReasoningTools
from agno.db.mongo import MongoDb

from agents.code_analyzer import safe_analyze
from agents.fix_suggestion_agent import safe_suggest
from agents.git_attribution_agent import safe_attribution
from agents.report_generator import safe_report
from agents.notification_coordinator import send_notifications
from agents.unified_agent import safe_unified_run

from config import GOOGLE_API_KEY, GITHUB_TOKEN, MONGODB_URL, SINGLE_PASS_MODE

db = MongoDb(db_url=MONGODB_URL)

def build_email_report_content(report: str, bugs: list, attribution: str, fixes: str,
                               responsible_authors: list, repo_url: str, branch: str,
                               analysis_text: str = "") -> str:
    """Build comprehensive email report content"""
    content = f"# Bug Detection Report\n\n"
    content += f"**Repository:** {repo_url}\n"
    content += f"**Branch:** {branch}\n\n"
    
    # Bug Summary
    content += f"## Summary\n\n"
    if bugs:
        content += f"**Total Bugs Found:** {len(bugs)}\n\n"
    else:
        content += f"**Total Bugs Found:** 0\n\n"
    
    # Responsible Authors
    if responsible_authors:
        content += f"**Responsible Authors:** {', '.join(responsible_authors)}\n\n"
    
    # Detailed Narrative
    if analysis_text:
        content += "## Analysis Details\n\n"
        content += analysis_text.strip() + "\n\n"

    if report:
        content += "## Bug Report (Markdown)\n\n"
        content += report.strip() + "\n\n"

    # Detailed Bug List
    if bugs:
        content += f"## Bugs Detected\n\n"
        for i, bug in enumerate(bugs, 1):
            if isinstance(bug, dict):
                file_path = bug.get("file", "Unknown")
                line = bug.get("line", "Unknown")
                desc = bug.get("description", "No description")
                content += f"### Bug {i}\n"
                content += f"- **File:** `{file_path}`\n"
                content += f"- **Line:** {line}\n"
                content += f"- **Description:** {desc}\n\n"
    else:
        content += f"## Bugs Detected\n\nNo bugs found in the analysis.\n\n"
    
    # Attribution Details
    if attribution and "Unknown" not in attribution and len(attribution) > 50:
        content += f"## Git Attribution\n\n"
        # Extract key attribution info (limit to meaningful content)
        attribution_clean = attribution.replace("Okay, I will", "").replace("Okay,", "")
        attribution_lines = [line for line in attribution_clean.split("\n") if line.strip() and len(line.strip()) > 20][:15]
        if attribution_lines:
            content += "\n".join(attribution_lines)
            content += "\n\n"
    
    # Fix Suggestions
    if fixes and len(fixes) > 0:
        content += f"## Recommended Fixes\n\n"
        # Extract key fix info (limit length, remove verbose intro)
        fixes_clean = fixes.replace("Okay, I can provide", "").replace("Okay,", "")
        fixes_preview = fixes_clean[:1500] if len(fixes_clean) > 1500 else fixes_clean
        content += fixes_preview
        if len(fixes_clean) > 1500:
            content += "\n\n... (see full report for complete fix suggestions)"
        content += "\n\n"
    
    return content

def make_bug_detection_workflow(repo_url: str, branch: str = "main"):
    latest_unified_payload: dict = {}

    # Executor functions using StepInput
    def analysis_executor(step_input: StepInput) -> StepOutput:
        data = step_input.input
        repo = data.get("repo_url")
        br   = data.get("branch")
        prompt = (
            f"Repository: {repo}\n"
            f"Branch: {br}\n\n"
            "Please analyse the code for bugs and vulnerabilities. "
            "For each bug found, provide the file path, line number, and description in JSON format."
        )
        result = safe_analyze(prompt)
        bugs = result.get("bugs", [])
        
        # Debug: Print what we found
        print(f"DEBUG analysis step: found {len(bugs) if bugs else 0} bugs")
        if bugs and len(bugs) > 0:
            print(f"DEBUG analysis step: first bug = {bugs[0]}")
        
        return {
            "analysis": result["analysis"], 
            "analysis_info": result["analysis_info"],
            "bugs": bugs if bugs else []  # Ensure bugs list is always present
        }

    def attribution_executor(step_input: StepInput) -> StepOutput:
        ctx = step_input.input  # assume previous step's output
        analysis      = ctx.get("analysis", "")
        analysis_info = ctx.get("analysis_info", {})
        bugs          = ctx.get("bugs", [])
        
        # If bugs is empty but analysis_info has bugs, extract them
        if not bugs and analysis_info:
            if isinstance(analysis_info, dict) and "bugs" in analysis_info:
                bugs = analysis_info["bugs"]
        
        # Debug
        print(f"DEBUG attribution step: received {len(bugs) if bugs else 0} bugs")
        
        # Build prompt with bug information
        prompt = (
            f"Repository: {repo_url}\n"
            f"Branch: {branch}\n\n"
        )
        
        if bugs and len(bugs) > 0:
            prompt += "Bugs found:\n"
            for bug in bugs:
                if isinstance(bug, dict):
                    file_path = bug.get("file", "Unknown")
                    line = bug.get("line", "Unknown")
                    desc = bug.get("description", "No description")
                    prompt += f"- {file_path}:{line} - {desc}\n"
            prompt += "\nIdentify which commit(s) or authors are responsible. Use Git blame if possible."
        else:
            prompt += f"Analysis summary: {analysis[:300]}\n\n"
            prompt += "Provide general attribution information for this repository."
        
        result = safe_attribution(prompt, analysis_info=analysis_info, bugs=bugs, repo_url=repo_url, branch=branch)
        
        # CRITICAL: Always pass bugs through!
        return {
            "attribution": result["attribution"], 
            "attribution_info": result["attribution_info"],
            "analysis": analysis,
            "analysis_info": analysis_info,
            "bugs": bugs if bugs else []  # Ensure bugs list is always present
        }

    def fix_suggestion_executor(step_input: StepInput) -> StepOutput:
        ctx = step_input.input
        analysis = ctx.get("analysis", "")
        analysis_info = ctx.get("analysis_info", {})
        bugs = ctx.get("bugs", [])
        
        # If bugs is empty but analysis_info has bugs, extract them
        if not bugs and analysis_info:
            if isinstance(analysis_info, dict) and "bugs" in analysis_info:
                bugs = analysis_info["bugs"]
        
        # Debug
        print(f"DEBUG fix_suggestion step: received {len(bugs) if bugs else 0} bugs")
        
        prompt = (
            f"Repository: {repo_url}\n"
            f"Branch: {branch}\n\n"
        )
        
        if bugs and len(bugs) > 0:
            prompt += "Bugs to fix:\n"
            for bug in bugs:
                if isinstance(bug, dict):
                    file_path = bug.get("file", "Unknown")
                    line = bug.get("line", "Unknown")
                    desc = bug.get("description", "No description")
                    prompt += f"- {file_path}:{line} - {desc}\n"
            prompt += "\nSuggest concrete, actionable fixes for each bug. Be specific and concise."
        else:
            prompt += f"Analysis summary: {analysis[:300]}\n\n"
            prompt += "Suggest general best practices and improvements."
        
        result = safe_suggest(prompt)
        
        # CRITICAL: Always pass all data through!
        return {
            "fixes": result["fixes"], 
            "fixes_info": result["fixes_info"],
            "analysis": analysis,
            "analysis_info": analysis_info,
            "bugs": bugs if bugs else [],  # Ensure bugs list is always present
            "attribution": ctx.get("attribution", ""),
            "attribution_info": ctx.get("attribution_info", {})
        }

    def report_executor(step_input: StepInput) -> StepOutput:
        ctx = step_input.input
        analysis    = ctx.get("analysis", "")
        attribution = ctx.get("attribution", "")
        fixes       = ctx.get("fixes", "")
        bugs        = ctx.get("bugs", [])
        analysis_info = ctx.get("analysis_info", {})
        attribution_info = ctx.get("attribution_info", {})
        
        # Ensure we have bugs - try to get from analysis_info if bugs list is empty
        if not bugs and analysis_info:
            if isinstance(analysis_info, dict) and "bugs" in analysis_info:
                bugs = analysis_info["bugs"]
        
        # Debug
        print(f"DEBUG report step: received {len(bugs) if bugs else 0} bugs")
        
        # Build concise prompt with actual bug data
        bug_list_text = ""
        if bugs and len(bugs) > 0:
            bug_list_text = "\nBugs Found:\n"
            for i, bug in enumerate(bugs, 1):
                if isinstance(bug, dict):
                    file_path = bug.get("file", "Unknown")
                    line = bug.get("line", "Unknown")
                    desc = bug.get("description", "No description")
                    bug_list_text += f"{i}. {file_path}:{line} - {desc}\n"
        else:
            bug_list_text = "\nNo bugs found.\n"
        
        # Extract attribution authors
        authors = []
        if attribution_info and "attributions" in attribution_info:
            for attr in attribution_info["attributions"]:
                if isinstance(attr, dict) and "author" in attr:
                    author = attr["author"]
                    if author and author not in authors:
                        authors.append(author)
        
        # Extract fix suggestions
        fixes_text = ""
        if fixes:
            fixes_text = f"\nFix Suggestions:\n{fixes[:500]}\n"  # Limit length
        
        prompt = (
            f"Repository: {repo_url}\n"
            f"Branch: {branch}\n"
            f"{bug_list_text}\n"
            f"Attribution: {attribution[:300]}\n"
            f"{fixes_text}\n"
            f"Create a concise bug report with: (1) Brief summary, (2) Bug list with files/lines, (3) Responsible authors, (4) Recommended fixes. Be precise and actionable."
        )
        result = safe_report(prompt)
        
        # Ensure bugs are preserved
        return {
            "report": result["report"], 
            "report_info": result["report_info"],
            "analysis": analysis,
            "attribution": attribution,
            "fixes": fixes,
            "bugs": bugs,  # Make sure bugs are passed
            "analysis_info": analysis_info,
            "attribution_info": attribution_info
        }
    
    def notification_executor(step_input: StepInput) -> StepOutput:
        nonlocal latest_unified_payload
        ctx = step_input.input
        report = ctx.get("report", "")
        report_info = ctx.get("report_info", {})
        bugs = ctx.get("bugs", [])
        analysis = ctx.get("analysis", "")
        attribution = ctx.get("attribution", "")
        fixes = ctx.get("fixes", "")
        analysis_info = ctx.get("analysis_info", {})
        attribution_info = ctx.get("attribution_info", {})

        if SINGLE_PASS_MODE and latest_unified_payload:
            merged_ctx = latest_unified_payload.copy()
            merged_ctx.update(ctx)
            ctx = merged_ctx
            report = ctx.get("report", report)
            report_info = ctx.get("report_info", report_info)
            bugs = ctx.get("bugs", bugs)
            analysis = ctx.get("analysis", analysis)
            attribution = ctx.get("attribution", attribution)
            fixes = ctx.get("fixes", fixes)
            analysis_info = ctx.get("analysis_info", analysis_info)
            attribution_info = ctx.get("attribution_info", attribution_info)
        
        # Extract bugs from multiple sources - this is critical!
        if not bugs:
            if analysis_info and isinstance(analysis_info, dict) and "bugs" in analysis_info:
                bugs = analysis_info["bugs"]
        
        # Debug: Print what we have
        print(f"DEBUG notification: bugs count = {len(bugs) if bugs else 0}")
        if bugs:
            print(f"DEBUG notification: first bug = {bugs[0] if bugs else 'None'}")
        
        # Extract responsible authors from attribution
        responsible_authors = []
        if attribution_info and "attributions" in attribution_info:
            for attr in attribution_info["attributions"]:
                if isinstance(attr, dict) and "author" in attr:
                    author = attr["author"]
                    if author and author not in responsible_authors and author != "Unknown":
                        responsible_authors.append(author)
        
        # If no authors from attribution, try to extract from attribution text
        if not responsible_authors and attribution:
            import re
            # Look for patterns like "by **Author Name**" or "Author: Name" or "Contributor: Name"
            author_patterns = [
                r'by\s+\*\*([^*]+)\*\*',
                r'Author[:\s]+([A-Za-z0-9\-_]+)',
                r'author[:\s]+([A-Za-z0-9\-_]+)',
                r'Contributor[:\s]+([A-Za-z0-9\-_]+)',
                r'contributor[:\s]+([A-Za-z0-9\-_]+)',
                r'"login":\s*"([^"]+)"',  # JSON pattern
            ]
            for pattern in author_patterns:
                matches = re.findall(pattern, attribution, re.IGNORECASE)
                for match in matches:
                    if match and match not in responsible_authors and match != "Unknown" and len(match) > 2:
                        responsible_authors.append(match.strip())
        
        # If still no authors, use repo owner as fallback
        if not responsible_authors:
            try:
                if "/" in repo_url:
                    repo_part = repo_url.split("github.com/")[-1] if "github.com" in repo_url else repo_url
                    owner = repo_part.split("/")[0] if "/" in repo_part else None
                    if owner:
                        responsible_authors.append(owner)
            except:
                pass
        
        # Extract report summary
        report_summary = report_info.get("report_summary", "")
        if not report_summary or report_summary == "":
            if bugs:
                report_summary = f"Found {len(bugs)} bug(s) requiring attention"
            else:
                report_summary = "Code analysis completed - no critical bugs found"
        
        if not bugs and SINGLE_PASS_MODE and latest_unified_payload:
            bugs = latest_unified_payload.get("bugs", [])

        def _snippet(text: str, fallback: str) -> str:
            if not text:
                return fallback
            single_line = " ".join(text.strip().split())
            return single_line[:400] + ("..." if len(single_line) > 400 else "")

        summary_lines = [
            f"- Analysis: {_snippet(analysis, 'Not available')}",
            f"- Attribution: {_snippet(attribution, 'Not available')}",
            f"- Fix Suggestions: {_snippet(fixes, 'Not available')}",
            f"- Bug Report: {_snippet(report_summary, 'No report summary')}",
        ]
        if bugs:
            first_bug = bugs[0]
            fb_desc = first_bug.get("description", "No description")
            summary_lines.append(
                f"- Key Bug: {first_bug.get('file','Unknown')}:{first_bug.get('line','Unknown')} – {_snippet(fb_desc, 'No description')}"
            )
        if report_info.get("next_steps"):
            summary_lines.append(f"- Next Step: {report_info['next_steps'][0]}")

        bullet_summary = "\n".join(summary_lines)

        print("\n📋 Summary:")
        print(bullet_summary)
        print()

        if analysis:
            print(f"📌 Analysis Highlight: {_snippet(analysis, 'Not available')}")
        if bugs:
            print("🐞 Top Bugs:")
            for bug in bugs[:3]:
                print(f"   - {bug.get('file','Unknown')}:{bug.get('line','Unknown')} :: {bug.get('description','No description')}")
        if fixes:
            print(f"🛠️ Fix Overview: {_snippet(fixes, 'Not available')}")
        print()

        # Build comprehensive report content for email
        email_report_content = build_email_report_content(
            report=report,
            bugs=bugs,
            attribution=attribution,
            fixes=fixes,
            responsible_authors=responsible_authors,
            repo_url=repo_url,
            branch=branch,
            analysis_text=analysis
        )
        
        # Send notifications (email only by default)
        notification_results = {}
        
        try:
            # Send email notification with comprehensive content
            notification_results = send_notifications(
                report_content=email_report_content,  # Use enhanced content
                report_summary=report_summary,
                bugs=bugs,
                repo_url=repo_url,
                branch=branch,
                attribution_info=attribution_info,
                responsible_authors=responsible_authors,
                fixes=fixes,
                slack_channel=None,  # Skip Slack
                create_jira_tickets=False,  # Skip Jira
                send_email=True,  # Send email
                bullet_summary=bullet_summary,
                report_info=report_info
            )
            
            # Print email status
            email_status = notification_results.get("email", {})
            if email_status.get("status") == "success":
                print("✅ Email sent successfully")
            elif email_status.get("status") == "error":
                print(f"⚠️ Email sending failed: {email_status.get('message', 'Unknown error')}")
            else:
                print(f"ℹ️ Email: {email_status.get('message', 'Not sent')}")
                
        except Exception as e:
            print(f"⚠️ Error sending notifications: {e}")
            import traceback
            traceback.print_exc()
            notification_results["email"] = {"status": "error", "message": str(e)}
        
        return {
            "notifications": notification_results,
            "report": report,
            "report_info": report_info
        }

    # Unified executor (optional single-pass mode)
    def unified_executor(step_input: StepInput) -> StepOutput:
        nonlocal latest_unified_payload
        data = step_input.input
        repo = data.get("repo_url")
        br = data.get("branch")
        result = safe_unified_run(repo, br)
        bugs = result.get("bugs", []) or []
        attributions = result.get("attributions", []) or []
        report_summary = result.get("report_summary", "")

        latest_unified_payload = result.copy()

        return {
            "analysis": result.get("analysis", ""),
            "analysis_info": {"bugs": bugs},
            "bugs": bugs,
            "attribution": result.get("attribution", ""),
            "attribution_info": {"attributions": attributions},
            "fixes": result.get("fixes", ""),
            "fixes_info": {"suggestions": result.get("next_steps", [])},
            "report": result.get("report", ""),
            "report_info": {
                "report_summary": report_summary,
                "responsible_authors": [attr.get("author") for attr in attributions if isinstance(attr, dict) and attr.get("author")],
                "next_steps": result.get("next_steps", []),
            }
        }

    # Define steps
    analysis_step       = Step(name="Code Analysis",       executor=analysis_executor)
    attribution_step    = Step(name="Git Attribution",      executor=attribution_executor)
    fix_suggestion_step = Step(name="Fix Suggestions",      executor=fix_suggestion_executor)
    report_step         = Step(name="Report Generation",    executor=report_executor)
    notification_step   = Step(name="Send Notifications",   executor=notification_executor)

    if SINGLE_PASS_MODE:
        print("ℹ️ SINGLE_PASS_MODE enabled: running unified bug detection step")
        steps = [Step(name="Unified Bug Review", executor=unified_executor), notification_step]
    else:
        steps = [analysis_step, attribution_step, fix_suggestion_step, report_step, notification_step]

    workflow = Workflow(
        name="Bug Detection Pipeline",
        steps=steps,
        db=db
    )

    # Create team (optional) if you still want a team object
    team = Team(
        name="Bug Detection Team",
        members=[],
        model=Gemini(id="gemini-2.0-flash", api_key=GOOGLE_API_KEY),
        tools=[ GithubTools(access_token=GITHUB_TOKEN), ReasoningTools() ],
        db=db,
        session_state={},
        instructions=["Coordinate code analysis, attribution, fix suggestion and reporting."],
        markdown=True
    )

    # Return the workflow
    return workflow
