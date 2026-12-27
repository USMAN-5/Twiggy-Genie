from typing import Annotated, Any, TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict, total=False):

    messages: Annotated[
        list[BaseMessage],
        add_messages
    ]

    user_id: str

    user_profile: dict[str, Any]

    conversation_id: str

    tool_trace: list[dict[str, Any]]

    pending_confirmation_id: str | None

    pending_total: float

    confirmation_stage: str

    tool_calls: int

    response: str

    error: str | None
