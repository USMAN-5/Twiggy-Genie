from datetime import datetime, timezone
from typing import Any

from langchain_core.messages import (
    messages_to_dict,
    messages_from_dict
)

from app.database import db


MAX_HISTORY_TURNS = 10


def trim_history(messages):

    human_positions = [
        index
        for index, message in enumerate(messages)
        if message.type == "human"
    ]

    if len(human_positions) > MAX_HISTORY_TURNS:

        start = human_positions[-MAX_HISTORY_TURNS]

        return messages[start:]

    return messages


def load_conversation(
    user_id: str,
    conversation_id: str
) -> dict[str, Any]:

    document = db.conversations.find_one({
        "user_id": user_id,
        "conversation_id": conversation_id
    })

    if not document:

        return {
            "messages": [],
            "pending_confirmation_id": None,
            "pending_total": 0,
            "confirmation_stage": "none"
        }

    return {
        "messages": messages_from_dict(
            document.get("messages", [])
        ),
        "pending_confirmation_id": document.get(
            "pending_confirmation_id"
        ),
        "pending_total": document.get(
            "pending_total", 0
        ),
        "confirmation_stage": document.get(
            "confirmation_stage", "none"
        )
    }


def save_conversation(
    user_id: str,
    conversation_id: str,
    state: dict[str, Any]
):

    messages = trim_history(
        state.get("messages", [])
    )

    now = datetime.now(timezone.utc)

    db.conversations.update_one(
        {
            "user_id": user_id,
            "conversation_id": conversation_id
        },
        {
            "$set": {
                "messages": messages_to_dict(
                    messages
                ),
                "pending_confirmation_id": state.get(
                    "pending_confirmation_id"
                ),
                "pending_total": state.get(
                    "pending_total", 0
                ),
                "confirmation_stage": state.get(
                    "confirmation_stage", "none"
                ),
                "updated_at": now
            },
            "$setOnInsert": {
                "created_at": now
            }
        },
        upsert=True
    )


def delete_conversation(
    user_id: str,
    conversation_id: str
) -> bool:

    result = db.conversations.delete_one({
        "user_id": user_id,
        "conversation_id": conversation_id
    })

    return result.deleted_count > 0


def list_conversations(
    user_id: str
) -> list[dict[str, Any]]:

    conversations = db.conversations.find(
        {"user_id": user_id},
        {
            "_id": 0,
            "conversation_id": 1,
            "created_at": 1,
            "updated_at": 1
        }
    ).sort("updated_at", -1).limit(50)

    return list(conversations)
