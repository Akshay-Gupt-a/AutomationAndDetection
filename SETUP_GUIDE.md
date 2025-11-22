# Quick Setup Guide for Beginners

This guide will help you set up the Bug Detection System step by step.

## Step 1: Install Python

1. Download Python from [python.org](https://www.python.org/downloads/)
2. During installation, **make sure to check "Add Python to PATH"**
3. Verify installation:
   ```bash
   python --version
   ```
   You should see Python 3.11 or higher.

## Step 2: Install MongoDB

### Option A: Local MongoDB (Recommended for beginners)

1. Download MongoDB Community Edition from [mongodb.com](https://www.mongodb.com/try/download/community)
2. Install it following the installer instructions
3. MongoDB will start automatically as a service
4. Verify it's running:
   ```bash
   # On Windows, check Services
   # On Linux/Mac:
   sudo systemctl status mongod
   ```

### Option B: MongoDB Atlas (Cloud - Easier)

1. Go to [MongoDB Atlas](https://www.mongodb.com/cloud/atlas)
2. Sign up for a free account
3. Create a free cluster (M0)
4. Create a database user
5. Get your connection string (looks like: `mongodb+srv://username:password@cluster.mongodb.net/bug_detection`)

## Step 3: Get API Keys

### Google Gemini API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the key (starts with `AIza...`)

### GitHub Personal Access Token

1. Go to [GitHub Settings > Developer settings > Personal access tokens > Tokens (classic)](https://github.com/settings/tokens)
2. Click "Generate new token (classic)"
3. Give it a name like "Bug Detection System"
4. Select the `repo` scope (full control of private repositories)
5. Click "Generate token"
6. **Copy the token immediately** (you won't see it again!)

## Step 4: Set Up the Project

1. **Navigate to the project directory**
   ```bash
   cd Automation6
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv env
   ```

3. **Activate the virtual environment**
   - On Windows:
     ```bash
     env\Scripts\activate
     ```
   - On Linux/Mac:
     ```bash
     source env/bin/activate
     ```
   
   You should see `(env)` at the beginning of your command line.

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Step 5: Create .env File

1. Create a file named `.env` in the project root directory
2. Copy the following template and fill in your values:

```env
# Required - Get from Google AI Studio
GOOGLE_API_KEY=your_google_api_key_here
GEMINI_API_KEY=your_google_api_key_here

# Required - Get from GitHub
GITHUB_TOKEN=your_github_token_here

# Required - MongoDB connection
MONGODB_URL=mongodb://localhost:27017/bug_detection
# OR for MongoDB Atlas:
# MONGODB_URL=mongodb+srv://username:password@cluster.mongodb.net/bug_detection

# Required - Repository to analyze
REPO_URL=https://github.com/owner/repository
TARGET_BRANCH=main

# Optional - Slack (skip if you don't use Slack)
SLACK_TOKEN=xoxb-your-slack-bot-token
SLACK_CHANNEL=#bug-reports

# Optional - Jira (skip if you don't use Jira)
JIRA_SERVER_URL=https://your-domain.atlassian.net
JIRA_USERNAME=your_jira_username
JIRA_PASSWORD=your_jira_password
JIRA_PROJECT_KEY=BUG

# Optional - Email (skip if you don't want email notifications)
SENDER_EMAIL=your_email@gmail.com
SENDER_NAME=Bug Detection System
SENDER_PASSKEY=your_app_password
RECEIVER_EMAIL=manager@company.com
```

## Step 6: Test the Setup

1. **Test MongoDB connection**
   ```bash
   python test_mongo.py
   ```
   You should see: `✅ Connected to MongoDB successfully.`

2. **Test API keys**
   ```bash
   python check.py
   ```
   You should see: `✅ Gemini key is valid`

3. **Run a test**
   ```bash
   python test_agent.py
   ```

## Step 7: Run the Pipeline

1. **Make sure your .env file has REPO_URL set**
   ```env
   REPO_URL=https://github.com/your-username/your-repo
   TARGET_BRANCH=main
   ```

2. **Run the pipeline**
   ```bash
   python run.py
   ```

## Troubleshooting

### "ModuleNotFoundError: No module named 'agno'"
- Make sure you activated the virtual environment
- Run `pip install -r requirements.txt` again

### "GOOGLE_API_KEY is missing"
- Check that your `.env` file is in the project root
- Make sure there are no spaces around the `=` sign
- Restart your terminal/IDE

### "MongoDB connection failed"
- If using local MongoDB: Make sure MongoDB is running
- If using Atlas: Check your connection string and make sure your IP is whitelisted

### "GITHUB_TOKEN is missing"
- Make sure you created a token with `repo` scope
- Check that the token is correct in your `.env` file

## Next Steps

- Read the main [README.md](README.md) for more details
- Set up optional integrations (Slack, Jira, Email)
- Configure GitHub Actions for CI/CD
- Customize the bug detection rules

## Need Help?

- Check the [README.md](README.md) for detailed documentation
- Review error messages carefully - they usually tell you what's wrong
- Make sure all API keys are valid and have the correct permissions

---

**Congratulations! You're all set up! 🎉**

