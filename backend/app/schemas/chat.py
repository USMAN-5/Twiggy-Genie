from typing import Any

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):

    message: str = Field(
        min_length=1,
        max_length=2000
    )

    conversation_id: str | None = Field(
        default=None,
        max_length=100
    )


class ChatResponse(BaseModel):

    conversation_id: str

    response: str

    tool_trace: list[dict[str, Any]] = Field(
        default_factory=list
    )

    tool_calls: int = 0

    latency_ms: float = 0

    confirmation_required: bool = False

    extra_confirmation_required: bool = False

    pending_total: float = 0
