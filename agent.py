import json

from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field

import config
from tools import send_email_tool, validate_email_tool


class EmailDraft(BaseModel):
    subject: str = Field(description="A clear, concise email subject line")
    body: str = Field(description="The full email body, including greeting and sign-off")


SYSTEM_PROMPT = """You are a professional email-writing assistant.

Process:
1. First, call validate_email_tool once for the sender address and once for the receiver address.
2. If both are valid, write the email.

Writing rules:
- Match the requested tone.
- Be clear, polite and concise. No filler.
- Start with a suitable greeting to the receiver.
- State the purpose early, include relevant details from the purpose, and end with a courteous closing.
- Sign off with the sender's name, as given.
- Do not invent facts such as dates, names or numbers that were not provided. If a detail is needed
  but missing, use a short placeholder in square brackets, for example [date].
"""


def _get_llm() -> ChatGroq:
    if not config.GROQ_API_KEY or config.GROQ_API_KEY.startswith("your_"):
        raise ValueError(
            "GROQ_API_KEY is missing. Add a valid Groq API key to the .env file."
        )
    if not config.GROQ_API_KEY.startswith("gsk_"):
        raise ValueError(
            "GROQ_API_KEY is invalid. Groq API keys start with 'gsk_'. "
            "Replace the key in the .env file."
        )
    return ChatGroq(
        model=config.GROQ_MODEL,
        api_key=config.GROQ_API_KEY,
        temperature=0.4,
    )


def _name_from_email(email: str) -> str:
    return email.split("@")[0].replace(".", " ").replace("_", " ").title()


def generate_draft(sender_email: str, receiver_email: str, purpose: str, tone: str = "Professional") -> dict:
    """Run the agent: validate addresses with a tool, then draft the email."""
    llm = _get_llm()
    tools = [validate_email_tool]
    tool_map = {t.name: t for t in tools}
    llm_with_tools = llm.bind_tools(tools)

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(
            content=(
                f"Sender email: {sender_email}\n"
                f"Sender name: {_name_from_email(sender_email)}\n"
                f"Receiver email: {receiver_email}\n"
                f"Tone: {tone}\n"
                f"Purpose of the email: {purpose}"
            )
        ),
    ]

    # Stage 1: tool-calling loop
    for _ in range(4):
        response = llm_with_tools.invoke(messages)
        messages.append(response)
        if not response.tool_calls:
            break
        for call in response.tool_calls:
            result = tool_map[call["name"]].invoke(call["args"])
            if isinstance(result, dict) and result.get("valid") is False:
                raise ValueError(f"Invalid email address: {result.get('error')}")
            messages.append(ToolMessage(content=json.dumps(result), tool_call_id=call["id"]))

    # Stage 2: structured draft
    messages.append(HumanMessage(content="Now write the final email."))
    draft = llm.with_structured_output(EmailDraft).invoke(messages)

    return {"subject": draft.subject, "body": draft.body}


def send_approved_email(sender_email: str, receiver_email: str, subject: str, body: str) -> dict:
    """Send the email. Call this only after the user has approved the draft."""
    return send_email_tool.invoke(
        {
            "sender_email": sender_email,
            "receiver_email": receiver_email,
            "subject": subject,
            "body": body,
        }
    )