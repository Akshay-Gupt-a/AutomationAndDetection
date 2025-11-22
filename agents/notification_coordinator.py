# Notification Coordinator - Sends reports to Slack, Jira, and Email
from agents.slack_agent import send_slack_message_direct
from agents.jira_agent import create_jira_issue_direct
from agents.email_agent import send_email_report
from typing import Dict, List, Optional
from datetime import datetime
from pathlib import Path

from config import (
    ENABLE_SLACK,
    ENABLE_JIRA,
    SLACK_TOKEN,
    SLACK_CHANNEL as DEFAULT_SLACK_CHANNEL,
    JIRA_SERVER_URL,
    JIRA_TOKEN,
    JIRA_USERNAME,
    JIRA_PASSWORD,
)
from utils.report_exporter import export_report_files

def send_notifications(
    report_content: str,
    report_summary: str,
    bugs: List[Dict],
    repo_url: str,
    branch: str,
    slack_channel: Optional[str] = None,
    create_jira_tickets: bool = True,
    send_email: bool = True,
    attribution_info: Optional[Dict] = None,
    responsible_authors: Optional[List[str]] = None,
    fixes: Optional[str] = None,
    bullet_summary: Optional[str] = None,
    report_info: Optional[Dict] = None,
) -> Dict[str, Dict]:
    """
    Send bug reports to all configured notification channels
    
    Args:
        report_content: Full markdown report content
        report_summary: Short summary of the report
        bugs: List of bug dictionaries with file, line, description, etc.
        repo_url: Repository URL
        branch: Branch name
        slack_channel: Slack channel (optional, uses default from config)
        create_jira_tickets: Whether to create Jira tickets
        send_email: Whether to send email
    
    Returns:
        Dictionary with status of each notification channel
    """
    results: Dict[str, Dict] = {}
    
    target_slack_channel = slack_channel or DEFAULT_SLACK_CHANNEL
    slack_enabled = ENABLE_SLACK and SLACK_TOKEN and target_slack_channel
    if slack_enabled:
        slack_message = f"🐛 *Bug Detection Report*\n\n"
        slack_message += f"*Repository:* {repo_url}\n"
        slack_message += f"*Branch:* {branch}\n\n"
        slack_message += f"*Summary:* {report_summary}\n\n"
        slack_message += f"*Total Bugs Found:* {len(bugs)}\n\n"
        
        if bugs:
            slack_message += "*Top Bugs:*\n"
            for i, bug in enumerate(bugs[:5], 1):
                file_path = bug.get("file", "Unknown")
                line = bug.get("line", "Unknown")
                description = bug.get("description", "No description")[:200]
                slack_message += f"{i}. `{file_path}:{line}` - {description}\n"
        
        if bullet_summary:
            slack_message += f"\n*Highlights:*\n{bullet_summary}\n"
        
        try:
            slack_result = send_slack_message_direct(target_slack_channel, slack_message)
            results["slack"] = slack_result
        except Exception as e:
            results["slack"] = {"status": "error", "message": str(e)}
    
    # Create Jira tickets
    jira_creds_ready = JIRA_SERVER_URL and (JIRA_TOKEN or (JIRA_USERNAME and JIRA_PASSWORD))
    if create_jira_tickets and ENABLE_JIRA and jira_creds_ready and bugs:
        try:
            # Create one Jira issue for all bugs (or create individual issues)
            jira_description = f"*Repository:* {repo_url}\n*Branch:* {branch}\n\n"
            jira_description += f"*Summary:* {report_summary}\n\n"
            jira_description += "*Bugs Detected:*\n\n"
            
            for bug in bugs:
                file_path = bug.get("file", "Unknown")
                line = bug.get("line", "Unknown")
                description = bug.get("description", "No description")
                jira_description += f"*File:* {file_path}:{line}\n"
                jira_description += f"*Description:* {description}\n\n"
            
            jira_summary = f"Bug Detection Report: {len(bugs)} bug(s) found in {repo_url}"
            priority = "High" if len(bugs) > 5 else "Medium"
            
            jira_result = create_jira_issue_direct(
                summary=jira_summary,
                description=jira_description,
                issue_type="Bug",
                priority=priority
            )
            results["jira"] = jira_result
        except Exception as e:
            results["jira"] = {"status": "error", "message": str(e)}
    
    # Send Email
    if send_email:
        try:
            # Format email subject
            repo_name = repo_url.split("/")[-1] if "/" in repo_url else repo_url
            repo_name = repo_name.replace(".git", "").strip("/")
            bug_count = len(bugs) if bugs else 0
            email_subject = f"🐛 Bug Report: {bug_count} bug(s) in {repo_name} ({branch})"
            
            # Format email body with comprehensive, well-structured content
            email_body = f"""Bug Detection Report
{'='*70}

REPOSITORY: {repo_url}
BRANCH: {branch}
DATE: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{'='*70}

EXECUTIVE SUMMARY:
{report_summary}

TOTAL BUGS FOUND: {bug_count}
{'='*70}

"""
            
            # Bullet summary section
            if bullet_summary:
                email_body += "BULLET SUMMARY:\n"
                email_body += f"{'-'*70}\n"
                email_body += bullet_summary.strip() + "\n"
                email_body += f"{'-'*70}\n\n"

            # Responsible Authors Section
            if responsible_authors and len(responsible_authors) > 0:
                email_body += f"RESPONSIBLE AUTHORS: {', '.join(responsible_authors)}\n"
                email_body += f"{'='*70}\n\n"
            
            # Detailed Bug List
            if bugs and len(bugs) > 0:
                email_body += "BUGS DETECTED:\n"
                email_body += f"{'='*70}\n\n"
                for i, bug in enumerate(bugs, 1):
                    if isinstance(bug, dict):
                        file_path = bug.get("file", "Unknown")
                        line = bug.get("line", "Unknown")
                        description = bug.get("description", "No description")
                        # Clean up description (remove excessive length)
                        if len(description) > 300:
                            description = description[:300] + "..."
                        
                        email_body += f"Bug #{i}:\n"
                        email_body += f"  File: {file_path}\n"
                        email_body += f"  Line: {line}\n"
                        email_body += f"  Description: {description}\n\n"
                email_body += f"{'='*70}\n\n"
            else:
                email_body += "BUGS DETECTED: None\n"
                email_body += f"{'='*70}\n\n"
            
            # Highlight section for quick scanning
            if bugs and len(bugs) > 0:
                email_body += "BUG HIGHLIGHTS:\n"
                email_body += f"{'-'*70}\n"
                for bug in bugs[:5]:
                    email_body += f"* `{bug.get('file','Unknown')}:{bug.get('line','Unknown')}` - {bug.get('description','No description')}\n"
                email_body += f"{'-'*70}\n\n"

            if report_info and report_info.get("next_steps"):
                email_body += "NEXT STEPS:\n"
                email_body += f"{'-'*70}\n"
                for step in report_info["next_steps"]:
                    email_body += f"- {step}\n"
                email_body += f"{'-'*70}\n\n"
            
            # Attribution Information
            if attribution_info and "attributions" in attribution_info and attribution_info["attributions"]:
                email_body += "GIT ATTRIBUTION:\n"
                email_body += f"{'='*70}\n"
                for attr in attribution_info["attributions"]:
                    if isinstance(attr, dict):
                        file_path = attr.get("file", "Unknown")
                        line = attr.get("line", "Unknown")
                        commit = attr.get("commit", "Unknown")
                        author = attr.get("author", "Unknown")
                        date = attr.get("date", "Unknown")
                        email_body += f"  File: {file_path}:{line}\n"
                        email_body += f"  Commit: {commit[:8] if len(commit) > 8 else commit}\n"
                        email_body += f"  Author: {author}\n"
                        email_body += f"  Date: {date}\n\n"
                email_body += f"{'='*70}\n\n"
            
            # Fix Suggestions (preview)
            if fixes and len(fixes) > 50:
                email_body += "RECOMMENDED FIXES (Summary):\n"
                email_body += f"{'='*70}\n"
                # Extract key points from fixes (first 800 chars)
                fixes_clean = fixes.replace("Okay, I can provide", "").replace("Okay,", "").strip()
                fixes_preview = fixes_clean[:800] if len(fixes_clean) > 800 else fixes_clean
                email_body += fixes_preview
                if len(fixes_clean) > 800:
                    email_body += "\n\n... (see full report for complete details)"
                email_body += f"\n\n{'='*70}\n\n"
            
            # Full Report Content (if provided and meaningful)
            if report_content and len(report_content) > 100:
                email_body += "DETAILED REPORT:\n"
                email_body += f"{'='*70}\n"
                # Use the provided report content (it should already be formatted)
                email_body += report_content
                email_body += f"\n\n{'='*70}\n\n"
            
            email_body += f"""
This is an automated report from the Bug Detection System.
Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{'='*70}
"""
            
            generated_files = export_report_files(email_body, report_summary)
            attachments: List[Dict] = []

            if generated_files:
                print(f"📄 Local report copies: {generated_files}")
                pdf_path = generated_files.get("pdf")
                if pdf_path and Path(pdf_path).exists():
                    with open(pdf_path, "rb") as pdf_file:
                        attachments.append({
                            "filename": Path(pdf_path).name,
                            "content": pdf_file.read(),
                            "mime_type": "application/pdf"
                        })

            email_result = send_email_report(email_subject, email_body, attachments=attachments)
            if isinstance(email_result, dict):
                email_result["exports"] = generated_files
            results["email"] = email_result
        except Exception as e:
            print(f"⚠️ Error formatting/sending email: {e}")
            import traceback
            traceback.print_exc()
            results["email"] = {"status": "error", "message": str(e)}
    
    return results

