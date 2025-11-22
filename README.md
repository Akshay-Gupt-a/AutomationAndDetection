# Bug Detection System - AI-Powered Code Analysis

An intelligent Agentic + Generative AI system that automatically detects code bugs, explains them in simple language, suggests fixes, attributes responsibility via Git, and sends structured reports to managers via Slack, Jira, and Email.

## 🎯 Features

- **🐛 Bug Detection**: Automatically detects bugs and vulnerabilities in code
- **📝 Simple Explanations**: Explains bugs in easy-to-understand language
- **🔧 Fix Suggestions**: Provides automatic fix suggestions and best practices
- **👤 Responsibility Attribution**: Uses Git blame and SZZ algorithm to identify responsible developers
- **📊 Structured Reports**: Generates comprehensive reports for managers
- **🔔 Multi-Channel Notifications**: Sends reports to Slack, Jira, and Email
- **⚙️ CI/CD Integration**: Integrates seamlessly with GitHub Actions

## 🚀 Quick Start

### Prerequisites

- Python 3.11 or higher
- MongoDB (local or cloud)
- Google Gemini API key
- GitHub Personal Access Token
- (Optional) Slack, Jira, and Email credentials for notifications

### Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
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

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Set up environment variables**
   
   Create a `.env` file in the root directory with the following variables:
   
   ```env
   # Required
   GOOGLE_API_KEY=your_google_api_key_here
   GITHUB_TOKEN=your_github_token_here
   MONGODB_URL=mongodb://localhost:27017/bug_detection
   REPO_URL=https://github.com/owner/repository
   TARGET_BRANCH=main
   
   # Optional - Slack
   SLACK_TOKEN=xoxb-your-slack-bot-token
   SLACK_CHANNEL=#bug-reports
   
   # Optional - Jira
   JIRA_SERVER_URL=https://your-domain.atlassian.net
   JIRA_USERNAME=your_jira_username
   JIRA_PASSWORD=your_jira_password
   JIRA_PROJECT_KEY=BUG
   
   # Optional - Email
   SENDER_EMAIL=your_email@gmail.com
   SENDER_NAME=Bug Detection System
   SENDER_PASSKEY=your_app_password
   RECEIVER_EMAIL=manager@company.com
   ```

### Getting API Keys

#### 1. Google Gemini API Key
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the key and add it to your `.env` file

#### 2. GitHub Personal Access Token
1. Go to [GitHub Settings > Developer settings > Personal access tokens](https://github.com/settings/tokens)
2. Click "Generate new token (classic)"
3. Select scopes: `repo` (full control of private repositories)
4. Copy the token and add it to your `.env` file

#### 3. MongoDB Setup
- **Local MongoDB**: Install MongoDB locally and use `mongodb://localhost:27017/bug_detection`
- **MongoDB Atlas** (Cloud): Create a free cluster at [MongoDB Atlas](https://www.mongodb.com/cloud/atlas) and use the connection string

#### 4. Slack Token (Optional)
1. Go to [Slack API](https://api.slack.com/apps)
2. Create a new app
3. Add "Bot Token Scopes": `chat:write`, `channels:read`
4. Install the app to your workspace
5. Copy the Bot User OAuth Token (starts with `xoxb-`)

#### 5. Jira Credentials (Optional)
1. Go to your Jira instance
2. Go to Account Settings > Security > API Tokens
3. Create an API token
4. Use your email as username and the token as password

#### 6. Email Setup (Optional - Gmail)
1. Enable 2-Factor Authentication on your Gmail account
2. Go to [Google App Passwords](https://support.google.com/accounts/answer/185833)
3. Create an app password for "Mail"
4. Use this password as `SENDER_PASSKEY`

## 📖 Usage

### Running the Pipeline

1. **Set your repository URL in `.env`**
   ```env
   REPO_URL=https://github.com/owner/repository
   TARGET_BRANCH=main
   ```

2. **Run the pipeline**
   ```bash
   python run.py
   ```

### Running Individual Agents

You can also test individual agents:

```bash
# Test code analyzer
python -c "from agents.code_analyzer import safe_analyze; print(safe_analyze('Analyze this code for bugs'))"

# Test report generator
python test_agent.py
```

## 🔧 Project Structure

```
Automation6/
├── agents/                    # AI agents for different tasks
│   ├── code_analyzer.py      # Analyzes code for bugs
│   ├── git_attribution_agent.py  # Attributes bugs to commits/authors
│   ├── fix_suggestion_agent.py   # Suggests fixes
│   ├── report_generator.py       # Generates reports
│   ├── slack_agent.py            # Slack notifications
│   ├── jira_agent.py             # Jira integration
│   ├── email_agent.py            # Email notifications
│   ├── notification_coordinator.py  # Coordinates all notifications
│   └── bug_detection_team.py     # Main workflow orchestration
├── orchestration/            # Pipeline orchestration
│   ├── main.py              # Entry point
│   └── execution.py         # Pipeline execution
├── config.py                # Configuration management
├── gemini_client.py         # Gemini API client
├── requirements.txt         # Python dependencies
├── run.py                   # Main script
└── README.md               # This file
```

## 🔄 How It Works

1. **Code Analysis**: The system analyzes the repository code for bugs and vulnerabilities
2. **Git Attribution**: Uses Git blame to identify which commits and authors introduced bugs
3. **Fix Suggestions**: AI generates fix suggestions and best practices
4. **Report Generation**: Creates comprehensive reports with all findings
5. **Notifications**: Sends reports to Slack, Jira, and Email (if configured)

## 🚀 CI/CD Integration

### GitHub Actions

The project includes a GitHub Actions workflow that automatically runs bug detection on:
- Pull requests to `main` or `feature/**` branches
- Pushes to `main` branch
- Manual workflow dispatch

To set up GitHub Actions:

1. **Add secrets to your repository**
   - Go to Repository Settings > Secrets and variables > Actions
   - Add the following secrets:
     - `GOOGLE_API_KEY`
     - `GITHUB_TOKEN` (automatically provided)
     - `MONGODB_URL`
     - `SLACK_TOKEN` (optional)
     - `JIRA_SERVER_URL`, `JIRA_USERNAME`, `JIRA_PASSWORD` (optional)
     - `SENDER_EMAIL`, `SENDER_PASSKEY`, `RECEIVER_EMAIL` (optional)

2. **The workflow will automatically run** on pull requests and pushes

## 🐛 Troubleshooting

### Common Issues

1. **"GOOGLE_API_KEY is missing"**
   - Make sure you've created a `.env` file with your API key
   - Check that the key is valid at [Google AI Studio](https://makersuite.google.com/app/apikey)

2. **"GITHUB_TOKEN is missing"**
   - Create a GitHub Personal Access Token with `repo` scope
   - Add it to your `.env` file

3. **"MongoDB connection failed"**
   - Make sure MongoDB is running locally, or
   - Check your MongoDB Atlas connection string
   - Test connection with: `python test_mongo.py`

4. **"Slack/Jira/Email not working"**
   - These are optional features
   - Check that you've added the correct credentials to `.env`
   - The system will continue to work without these - it just won't send notifications

5. **Import errors**
   - Make sure you've activated your virtual environment
   - Run `pip install -r requirements.txt` again

## 📚 Learning Resources

- [Agno Framework Documentation](https://docs.agno.com)
- [Google Gemini API Docs](https://ai.google.dev/docs)
- [GitHub API Documentation](https://docs.github.com/en/rest)
- [MongoDB Documentation](https://www.mongodb.com/docs/)

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📝 License

This project is open source and available under the MIT License.

## 🆘 Support

If you encounter any issues:
1. Check the troubleshooting section above
2. Review the error messages in the console
3. Check that all environment variables are set correctly
4. Verify that all API keys are valid and have the correct permissions

## 🎓 For Beginners

### What is this project?

This project uses AI to automatically find bugs in your code. Think of it as a smart code reviewer that:
- Looks through your code
- Finds problems
- Explains them in simple terms
- Suggests how to fix them
- Tells you who wrote the buggy code
- Sends reports to your team

### Step-by-Step Setup (First Time)

1. **Install Python** (if not already installed)
   - Download from [python.org](https://www.python.org/downloads/)
   - Make sure to check "Add Python to PATH" during installation

2. **Install MongoDB** (choose one):
   - **Option A - Local**: Download from [mongodb.com](https://www.mongodb.com/try/download/community)
   - **Option B - Cloud (Easier)**: Sign up for free at [MongoDB Atlas](https://www.mongodb.com/cloud/atlas)

3. **Get API Keys** (follow the instructions above)

4. **Create the `.env` file** with your keys

5. **Run the setup commands** (see Installation section)

6. **Test it**: Run `python run.py`

### Understanding the Output

When you run the pipeline, you'll see:
- Analysis of bugs found
- Which files and lines have issues
- Who wrote the problematic code
- Suggested fixes
- Notifications sent (if configured)

## 🔮 Future Enhancements

- Support for more programming languages
- Custom rule configuration
- Integration with more CI/CD platforms
- Dashboard for viewing reports
- Historical trend analysis
- Automatic fix application (with approval)

---

**Happy Bug Hunting! 🐛🔍**

