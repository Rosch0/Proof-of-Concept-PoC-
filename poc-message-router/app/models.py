"""
Pydantic models for the Message Router API.
"""
from dataclasses import dataclass
from pydantic import BaseModel, EmailStr, Field


class RouteRequest(BaseModel):
    """Incoming request to route a user message to the appropriate department."""

    email: EmailStr = Field(
        ...,
        description="Sender's email address",
        examples=["jan.nowak@example.com"],
    )
    message: str = Field(
        ...,
        min_length=1,
        max_length=5000,
        description="The user's message to be analyzed and routed",
        examples=["Nie działa mi komputer"],
    )


class RouteResponse(BaseModel):
    """Response returned after routing a message."""

    status: str = Field(
        ...,
        description="Routing status",
        examples=["routed"],
    )
    department: str = Field(
        ...,
        description="The department email the message was forwarded to",
        examples=["it@example.com"],
    )
    message: str = Field(
        ...,
        description="Human-readable summary of the routing action",
        examples=["Your message has been forwarded to the IT department."],
    )


class ErrorResponse(BaseModel):
    """Error response model."""

    detail: str = Field(
        ...,
        description="Error description",
    )


@dataclass
class AgentDeps:
    """Dependencies injected into the AI agent at runtime."""

    sender_email: str
    original_message: str
    smtp_host: str = "mailpit"
    smtp_port: int = 1025
