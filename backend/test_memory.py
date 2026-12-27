import uuid

from langchain_core.messages import (
    HumanMessage,
    AIMessage
)

from app.agent.memory import (
    save_conversation,
    load_conversation,
    delete_conversation,
    list_conversations
)

from app.database import connect_db, close_db


def main():

    connect_db()

    user_id = str(uuid.uuid4())
    another_user = str(uuid.uuid4())
    conversation_id = str(uuid.uuid4())

    try:

        state = {
            "messages": [
                HumanMessage(
                    content="Find vegetarian dosa"
                ),
                AIMessage(
                    content=(
                        "Mysore Masala Dosa "
                        "is available for 343 rupees"
                    )
                )
            ],
            "pending_confirmation_id": None,
            "pending_total": 0,
            "confirmation_stage": "none"
        }

        save_conversation(
            user_id,
            conversation_id,
            state
        )

        print("[PASS] Conversation saved")

        loaded = load_conversation(
            user_id,
            conversation_id
        )

        assert len(loaded["messages"]) == 2

        assert loaded["messages"][0].content == (
            "Find vegetarian dosa"
        )

        print("[PASS] Conversation retrieved")

        loaded["messages"].append(
            HumanMessage(
                content="Add two of those"
            )
        )

        loaded["messages"].append(
            AIMessage(
                content="Added two dosas"
            )
        )

        save_conversation(
            user_id,
            conversation_id,
            loaded
        )

        updated = load_conversation(
            user_id,
            conversation_id
        )

        assert len(updated["messages"]) == 4

        print("[PASS] Multi-turn history saved")

        isolated = load_conversation(
            another_user,
            conversation_id
        )

        assert isolated["messages"] == []

        print("[PASS] Cross-user isolation verified")

        conversations = list_conversations(
            user_id
        )

        assert any(
            item["conversation_id"] == conversation_id
            for item in conversations
        )

        print("[PASS] Conversation listing successful")

        unauthorized_delete = delete_conversation(
            another_user,
            conversation_id
        )

        assert unauthorized_delete is False

        print("[PASS] Unauthorized deletion prevented")

        assert delete_conversation(
            user_id,
            conversation_id
        )

        deleted = load_conversation(
            user_id,
            conversation_id
        )

        assert deleted["messages"] == []

        print("[PASS] Conversation deletion successful")

        print("\n===================================")
        print("ALL CONVERSATION MEMORY TESTS PASSED")
        print("===================================")

    finally:

        delete_conversation(
            user_id,
            conversation_id
        )

        close_db()


if __name__ == "__main__":
    main()
