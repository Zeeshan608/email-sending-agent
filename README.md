# AI Email Assistant

An AI agent that writes professional emails from a single sentence. Enter the sender, the receiver and the purpose of the email. The agent drafts it, you review and edit it, and it is sent only after you approve it.

Built with Python, Streamlit, LangChain and Groq.

## Features

- **Purpose-driven drafting:** describe why you are writing, for example "request two days of sick leave from my manager", and get a complete email with a subject line and body.
- **Tone control:** choose Professional, Formal, Friendly, Polite and respectful, or Short and direct.
- **Agent with tools:** the agent validates both email addresses with a tool before it writes anything.
- **Human approval:** nothing is sent until you review the draft and click **Approve & Send**.
- **Editable drafts:** change the subject and body, or regenerate the draft.
- **Clear feedback:** a success message confirms the email was sent, and errors are shown in plain language.
- **Secure configuration:** API keys and passwords are loaded from environment variables and are never stored in the code.

## How It Works

```
Compose form  →  Drafting agent  →  Review and edit  →  Approve  →  Send via SMTP  →  Success message
                  │
                  └─ validate_email_tool checks the sender and receiver addresses
```

1. You enter the sender email, the receiver email, a tone and the purpose.
2. The agent calls `validate_email_tool` for both addresses. If either is invalid, it stops and tells you.
3. The language model writes a subject and body from your purpose.
4. You review the draft. You can edit it, regenerate it, or go back and change the details.
5. When you click **Approve & Send**, `send_email_tool` sends the email through SMTP.

## Tech Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| Agent framework | LangChain |
| Language model | Groq (`openai/gpt-oss-120b` by default) |
| Email validation | email-validator |
| Email delivery | SMTP (Gmail by default) |
| Configuration | python-dotenv |

## Project Structure

```
.
├── app.py              # Streamlit frontend (compose, review and sent screens)
├── agent.py            # Drafting agent and the approved-send function
├── tools.py            # validate_email_tool and send_email_tool
├── config.py           # Loads and checks settings from .env
├── requirements.txt    # Python dependencies
├── .env.example        # Template for the environment variables
├── .gitignore          # Keeps secrets and local files out of Git
└── .streamlit/
    └── config.toml     # Theme settings
```

## Getting Started

### Prerequisites

- Python 3.10 or newer
- A Groq API key from [console.groq.com](https://console.groq.com)
- A Gmail account with 2-Step Verification turned on, and a Gmail App Password

### 1. Download the project

Clone or download this repository, then open the project folder in a terminal.

### 2. Create and activate a virtual environment

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

macOS and Linux:

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install the dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the environment variables

Copy the template to a new `.env` file:

Windows:

```bash
copy .env.example .env
```

macOS and Linux:

```bash
cp .env.example .env
```

Then open `.env` and fill in your own values:

```
GROQ_API_KEY=
GROQ_MODEL=openai/gpt-oss-120b

SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=
SMTP_PASSWORD=
```

| Variable | Description |
|---|---|
| `GROQ_API_KEY` | Your Groq API key. |
| `GROQ_MODEL` | The Groq model used to write drafts. Choose one that supports tool calling. |
| `SMTP_HOST` | The SMTP server. Gmail uses `smtp.gmail.com`. |
| `SMTP_PORT` | The SMTP port. Gmail uses `587` with STARTTLS. |
| `SMTP_USERNAME` | The email account that sends the messages. |
| `SMTP_PASSWORD` | A Gmail App Password. Your normal Gmail password will not work. |

To create a Gmail App Password, turn on 2-Step Verification in your Google account, then open Security, then App passwords, and generate a 16-character password.

### 5. Run the app

```bash
streamlit run app.py
```

Streamlit prints a local address, usually `http://localhost:8501`. Open it in your browser. The sidebar shows **All settings loaded** when your `.env` file is complete.

## Usage

1. Enter the **sender email**, the **receiver email**, a **tone** and the **purpose of the email**.
2. Click **Generate Draft**.
3. Review the draft. Edit the subject or body if you want to.
4. Click **Approve & Send**.
5. A success message confirms that the email was sent.

Example purposes:

- Formally request two days of sick leave from my manager due to fever.
- Ask my teacher for an update on my progress in the course.
- Follow up with a client about an unpaid invoice.

## Security Notes

- Real keys and passwords belong only in `.env`, which is listed in `.gitignore` and must never be committed.
- Emails are sent from the account set in `SMTP_USERNAME`. The sender address typed in the form is added as the **Reply-To** address, because Gmail and most providers do not allow sending from an arbitrary address.
- This app has no user login. Anyone who can open the app can send email through the configured account. Run it locally, or add authentication and a send limit before making it available to other people.
- If a key is ever exposed, revoke it and create a new one.

## Troubleshooting

| Problem | Solution |
|---|---|
| Sidebar says settings are missing | Open `.env` and fill in every empty value. Restart the app after saving. |
| `401` error from Groq | The API key is wrong. Create a new key in the Groq console. |
| `429` error from the model provider | The account has no credit or has hit a rate limit. Wait, or switch to another model. |
| Model not found | Update `GROQ_MODEL` with a current model ID from the Groq console. |
| "Login failed" when sending | Use a Gmail App Password in `SMTP_PASSWORD`, not your normal password. |
| PowerShell blocks the virtual environment | Run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, then activate again. |
| Theme changes do not appear | Stop the app with `Ctrl + C` and start it again. |

## Future Improvements

- Password protection and a daily send limit for public deployment
- Attachments
- Saved email templates
- Sent-email history
- Support for more languages

## Author

**Zeeshan Ahmad**
