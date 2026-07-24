"""
AI Agent for message routing using pydantic-ai.

Uses a local Ollama LLM (via OpenAI-compatible API) to interpret user messages
and route them to the correct department via tool calling (send_email).
"""
import logging
import os

from pydantic_ai import Agent, RunContext
from pydantic_ai.models.openai import OpenAIModel

from app.models import AgentDeps
from app import email_service

logger = logging.getLogger(__name__)

# -- Configuration ----------------------------------------------------------

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://ollama:11434/v1")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")

VALID_DEPARTMENTS = {
    "human-resources@example.com",
    "help-desk@example.com",
    "it@example.com",
    "kadry@example.com",
    "other@example.com",
}

SYSTEM_PROMPT = """\
You are an automated message routing system.
Your ONLY allowed action is to forward the incoming message to the correct department by calling the `send_email` tool.
Do NOT respond with text. You MUST call the `send_email` tool.

Available departments:
- human-resources@example.com (handles HR matters, benefits, workplace issues, recruitment in English)
- help-desk@example.com (handles general help requests, office supplies, generic non-technical support)
- it@example.com (handles technical issues, software/hardware problems, computer errors, system access)
- kadry@example.com (handles vacation/leave requests, employee records, payroll, contracts in Polish)
- other@example.com (handles everything else - fallback)

Choose the best department, formulate a short subject summary, and call `send_email`.
"""

# -- Model & Agent -----------------------------------------------------------

model = OpenAIModel(
    model_name=OLLAMA_MODEL,
    base_url=OLLAMA_BASE_URL,
    api_key="ollama",  # Ollama doesn't require a real key
)

agent = Agent(
    model=model,
    deps_type=AgentDeps,
    system_prompt=SYSTEM_PROMPT,
    retries=2,
)


# -- Tool Definition ---------------------------------------------------------

@agent.tool
def send_email(
    ctx: RunContext[AgentDeps],
    recipient: str,
    subject: str,
    body: str,
) -> str:
    """
    Send an email to a department. You MUST call this tool to forward the user message.

    Args:
        recipient: Department email address (must be one of the valid departments).
        subject: Short summary of the issue.
        body: Original user message.

    Returns:
        Confirmation message.
    """
    # Validate department
    if recipient not in VALID_DEPARTMENTS:
        logger.warning("Agent tried invalid department: %s — falling back to other@", recipient)
        recipient = "other@example.com"

    try:
        email_service.send_email(
            smtp_host=ctx.deps.smtp_host,
            smtp_port=ctx.deps.smtp_port,
            recipient=recipient,
            subject=subject,
            body=body,
            reply_to=ctx.deps.sender_email,
        )
        return f"Email successfully sent to {recipient}"
    except Exception as e:
        logger.error("Failed to send email: %s", e)
        return f"Failed to send email: {e}"


# -- Public API --------------------------------------------------------------

async def route_message(sender_email: str, message: str) -> dict:
    """
    Route a user message to the appropriate department.

    Args:
        sender_email: The original sender's email address.
        message: The user's message text.

    Returns:
        Dict with status, department, and response message.
    """
    deps = AgentDeps(
        sender_email=sender_email,
        original_message=message,
        smtp_host=os.getenv("SMTP_HOST", "mailpit"),
        smtp_port=int(os.getenv("SMTP_PORT", "1025")),
    )

    logger.info("Routing message from %s: %.100s...", sender_email, message)

    result = await agent.run(
        f"You must forward this message by calling the send_email tool. Sender: {sender_email}. Message: {message}",
        deps=deps,
    )

    # Extract the department from tool calls
    department = _extract_department(result)

    return {
        "status": "routed",
        "department": department,
        "message": result.data,
    }


def _extract_department(result) -> str:
    """Try to extract the department email from the agent's tool calls."""
    try:
        import json
        for message in result.all_messages():
            if hasattr(message, "parts"):
                for part in message.parts:
                    if hasattr(part, "tool_name") and part.tool_name == "send_email":
                        args = {}
                        if hasattr(part, "args_as_dict"):
                            args = part.args_as_dict()
                        elif isinstance(part.args, dict):
                            args = part.args
                        elif isinstance(part.args, str):
                            args = json.loads(part.args)
                        
                        if isinstance(args, dict) and "recipient" in args:
                            return args["recipient"]
    except Exception as e:
        logger.error("Error extracting department: %s", e)
    return "other@example.com"
