# Email Setup Guide

## Quick Setup for Gmail

### Step 1: Enable 2-Factor Authentication
1. Go to your [Google Account Security](https://myaccount.google.com/security)
2. Enable 2-Step Verification if not already enabled

### Step 2: Create an App Password
1. Go to [Google App Passwords](https://support.google.com/accounts/answer/185833)
2. Or navigate to: Google Account → Security → 2-Step Verification → App passwords
3. Select "Mail" as the app
4. Select "Other (Custom name)" as the device
5. Enter "Bug Detection System" as the name
6. Click "Generate"
7. Copy the 16-character password (it will look like: `abcd efgh ijkl mnop`)

### Step 3: Configure .env File
Add these variables to your `.env` file:

```env
# Email Configuration
SENDER_EMAIL=your_email@gmail.com
SENDER_NAME=Bug Detection System
SENDER_PASSKEY=abcdefghijklmnop  # The 16-character app password (remove spaces)
RECEIVER_EMAIL=manager@company.com
```

### Step 4: Test Email
Run the pipeline:
```bash
python run.py
```

You should see:
- ✅ Email sent successfully

## Email Configuration Details

### Required Variables
- `SENDER_EMAIL`: Your Gmail address (e.g., `your_email@gmail.com`)
- `SENDER_PASSKEY`: Gmail App Password (16 characters, no spaces)
- `RECEIVER_EMAIL`: Email address to receive bug reports

### Optional Variables
- `SENDER_NAME`: Name shown in email sender (default: "Bug Detection System")

## Troubleshooting

### "Email configuration not set up"
- Check that all three variables are set in `.env` file
- Make sure there are no spaces around the `=` sign
- Restart your terminal/IDE after modifying `.env`

### "Authentication failed"
- Verify your App Password is correct (16 characters, no spaces)
- Make sure 2-Factor Authentication is enabled
- Try generating a new App Password

### "Email not sent"
- Check your internet connection
- Verify Gmail SMTP settings (should work automatically)
- Check that the receiver email is valid

## Email Format

The email will contain:
- Subject: 🐛 Bug Detection Report: X bug(s) found in [repository] ([branch])
- Body:
  - Repository and branch information
  - Summary of findings
  - Total bugs found
  - Detailed bug report
  - Bug details (file, line, description)
  - Timestamp

## Security Notes

- **Never commit your `.env` file** to version control
- App Passwords are safer than your regular password
- Each App Password can be revoked individually
- Use different App Passwords for different applications

## Other Email Providers

### Outlook/Hotmail
- Use your regular password (may need to enable "Less secure app access")
- SMTP: `smtp-mail.outlook.com`, Port: 587

### Yahoo
- Generate an App Password similar to Gmail
- SMTP: `smtp.mail.yahoo.com`, Port: 587

### Custom SMTP
You may need to modify `agents/email_agent.py` to use different SMTP settings.

---

**Note**: The current implementation uses Gmail SMTP. For other providers, you may need to modify the email agent configuration.

