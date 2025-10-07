# AI Bug Detection & Attribution Pipeline

**Automated system to analyze code, detect bugs/security issues, attribute them to authors, and suggest fixes across branches.**

---

## 1. Overview & Motivation

As software projects grow, manually finding logical bugs, security vulnerabilities or tracing who introduced them becomes difficult.  
This project builds a pipeline combining AI + Git blame logic to:

- Analyze code and detect issues  
- Attribute problematic code lines to commits/authors  
- Suggest fixes and best practices  
- Support analysis across multiple branches  

---

## 2. Features

- Static & AI-based bug / vulnerability detection  
- Git attribution using blame / commit history  
- Multi-branch support (e.g. `main`, `feature/…`, `bugfix/…`)  
- Safe wrappers to avoid crashes on missing metadata  
- Modular agent architecture (analyzer, fix suggester, reporter)  

---
## 3. Architecture (High Level)
[Repo URL + Branch] → Code Analyzer → Attribution Agent → Fix Suggestion Agent → Report Generator → Markdown output

## 4. Requirements

- Python 3.x  
- A GitHub personal access token with `repo` scope  
- Google / Gemini API credentials (if used)  
- Dependencies (list in `requirements.txt`)  

---

## 5. Setup & Installation

```bash
git clone https://github.com/YourUser/YourRepo.git
cd YourRepo
python -m venv env
source env/bin/activate   # or on Windows: `env\Scripts\activate`
pip install -r requirements.txt
# Export your keys / tokens:
export GITHUB_TOKEN="your_token"
export GOOGLE_API_KEY="your_api_key"

# Default (main branch):
python run.py

# For other branches:
TARGET_BRANCH=feature/welcome-message python run.py


=== Analysis ===
Detected hardcoded API key in main.js
Missing exception handling in controller…
=== Attribution ===
File `main.js`, line 42 → commit `abc123` by **Alice** …
=== Fix Suggestions ===
Move API key to config; wrap fetch in try/catch; add validation…
=== Final Report ===
---

