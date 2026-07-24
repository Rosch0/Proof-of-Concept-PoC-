"""
FastAPI application — Intelligent Message Router API.

Provides an endpoint to route user messages to the appropriate department
using an AI agent powered by a local Ollama LLM.
"""
import logging

from fastapi import FastAPI, HTTPException

from app.models import RouteRequest, RouteResponse, ErrorResponse
from app import agent

# -- Logging -----------------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

# -- FastAPI App -------------------------------------------------------------

app = FastAPI(
    title="Intelligent Message Router",
    description=(
        "AI-powered message routing service. Accepts user messages, "
        "interprets them using a local LLM (Ollama), and forwards them "
        "to the appropriate department via email."
    ),
    version="1.0.0",
    docs_url="/api/v1/docs",
    redoc_url="/api/v1/redoc",
    openapi_url="/api/v1/openapi.json",
)


# -- Endpoints ---------------------------------------------------------------

@app.post(
    "/api/v1/route",
    response_model=RouteResponse,
    responses={
        200: {
            "description": "Message successfully routed to a department",
            "model": RouteResponse,
        },
        422: {
            "description": "Validation error — invalid input",
        },
        500: {
            "description": "Internal server error during routing",
            "model": ErrorResponse,
        },
    },
    summary="Route a message to the appropriate department",
    description=(
        "Accepts a sender email and a free-form message. The AI agent analyzes "
        "the message content and forwards it to the most appropriate department "
        "email address. The original sender's email is set as the Reply-To header."
    ),
    tags=["Message Routing"],
)
async def route_message(request: RouteRequest) -> RouteResponse:
    """
    Route a user message to the correct department.

    The AI agent will:
    1. Analyze the message content
    2. Determine the appropriate department
    3. Send an email to that department via Mailpit
    4. Return the routing result
    """
    try:
        result = await agent.route_message(
            sender_email=str(request.email),
            message=request.message,
        )
        return RouteResponse(**result)

    except Exception as e:
        logger.exception("Error routing message: %s", e)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to route message: {str(e)}",
        )


@app.get(
    "/health",
    summary="Health check",
    tags=["System"],
)
async def health_check():
    """Returns service health status."""
    return {"status": "healthy"}
