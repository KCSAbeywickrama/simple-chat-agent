from __future__ import annotations

import logging
from collections import defaultdict
from typing import Any

from fastapi import FastAPI, HTTPException, status
from openai import OpenAI
from pydantic import BaseModel, Field, field_validator

from config import settings

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("simple-chat-agent")

client = OpenAI(api_key=settings.openai_api_key)

# Naive in-memory conversation store keyed by session_id.
# Fine for a test agent; resets when the pod restarts.
_sessions: dict[str, list[dict[str, str]]] = defaultdict(list)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, description="User input message")
    session_id: str = Field(description="Session identifier")
    context: dict[str, Any] = Field(
        default_factory=dict,
        description="JSON context passed through with the message",
    )

    @field_validator("session_id", mode="before")
    @classmethod
    def validate_session_id(cls, value: Any) -> str:
        if value is None:
            raise ValueError("session_id must be a non-empty string")
        trimmed = str(value).strip()
        if not trimmed:
            raise ValueError("session_id must be a non-empty string")
        return trimmed


class ChatResponse(BaseModel):
    response: str


app = FastAPI(title="Simple Chat Agent", version="0.1.0")


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    history = _sessions[request.session_id]
    history.append({"role": "user", "content": request.message})

    messages = [{"role": "system", "content": settings.system_prompt}, *history]

    try:
        completion = client.chat.completions.create(
            model=settings.openai_model,
            messages=messages,
        )
    except Exception:
        logger.exception("chat completion failed: session_id=%s", request.session_id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )

    answer = completion.choices[0].message.content or ""
    history.append({"role": "assistant", "content": answer})
    return ChatResponse(response=answer)
