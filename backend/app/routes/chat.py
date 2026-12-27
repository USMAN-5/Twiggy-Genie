
import asyncio
import logging
import time
import uuid

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from fastapi.security import (
    HTTPAuthorizationCredentials
)

from starlette.concurrency import run_in_threadpool

from pymongo.errors import (
    ConnectionFailure,
    ServerSelectionTimeoutError,
    NetworkTimeout
)

from app.schemas.chat import (
    ChatRequest,
    ChatResponse
)

from app.services.auth_service import (
    get_current_user,
    bearer_scheme
)

from app.agent.graph import run_agent

from app.agent.memory import (
    load_conversation,
    save_conversation,
    list_conversations,
    delete_conversation
)

from app.agent.confirmation import (
    handle_confirmation
)


logger = logging.getLogger("uvicorn.error")


router = APIRouter(
    prefix="/api/chat",
    tags=["AI Chat"]
)


# Prevent simultaneous requests from modifying
# the same user's conversation state.
CHAT_LOCKS = [
    asyncio.Lock() for _ in range(256)
]


def classify_chat_error(exc):

    error_type = type(exc).__name__

    upstream_status = getattr(
        exc, "status_code", None
    )

    if isinstance(
        exc,
        (
            ServerSelectionTimeoutError,
            ConnectionFailure,
            NetworkTimeout
        )
    ):

        return (
            503,
            "Database temporarily unavailable.",
            "DATABASE_CONNECTION_ERROR",
            {"Retry-After": "30"}
        )

    if (
        error_type == "RateLimitError"
        or upstream_status == 429
    ):

        headers = {}

        upstream_response = getattr(
            exc, "response", None
        )

        if upstream_response is not None:

            retry_after = upstream_response.headers.get(
                "Retry-After"
            )

            if retry_after:

                headers["Retry-After"] = retry_after

        if not headers:

            headers["Retry-After"] = "60"

        return (
            429,
            "AI provider usage limit reached.",
            "LLM_RATE_LIMIT",
            headers
        )

    if error_type in {
        "APITimeoutError",
        "ReadTimeout",
        "ConnectTimeout",
        "TimeoutError"
    }:

        return (
            504,
            "AI provider request timed out.",
            "AI_TIMEOUT",
            {"Retry-After": "30"}
        )

    if error_type in {
        "AuthenticationError",
        "PermissionDeniedError",
        "NotFoundError"
    } or upstream_status in {401, 403, 404}:

        return (
            424,
            "AI provider configuration requires attention.",
            "AI_CONFIGURATION_ERROR",
            {}
        )

    if (
        error_type == "BadRequestError"
        or upstream_status == 400
    ):

        return (
            422,
            "AI provider rejected the generated request.",
            "AI_REQUEST_ERROR",
            {}
        )

    if error_type in {
        "APIConnectionError",
        "ConnectError",
        "RemoteProtocolError"
    }:

        return (
            503,
            "AI service connection failed.",
            "AI_CONNECTION_ERROR",
            {"Retry-After": "30"}
        )

    if upstream_status in {
        500, 502, 503, 504
    }:

        return (
            503,
            "Upstream AI service temporarily unavailable.",
            "UPSTREAM_SERVICE_ERROR",
            {"Retry-After": "30"}
        )

    return (
        503,
        "AI assistant is temporarily unavailable.",
        "UNCLASSIFIED_CHAT_ERROR",
        {}
    )


@router.post("", response_model=ChatResponse)
async def chat(
    payload: ChatRequest,
    user: dict = Depends(get_current_user),
    credentials: HTTPAuthorizationCredentials = Depends(
        bearer_scheme
    )
):

    started = time.perf_counter()

    request_id = str(uuid.uuid4())

    message = payload.message.strip()

    if not message:

        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )

    if credentials is None:

        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )

    token = credentials.credentials

    user_id = user["id"]

    conversation_id = (
        payload.conversation_id
        or str(uuid.uuid4())
    )

    lock = CHAT_LOCKS[
        hash(user_id) % len(CHAT_LOCKS)
    ]

    stage = "load_conversation"

    async with lock:

        try:

            previous = await run_in_threadpool(
                load_conversation,
                user_id,
                conversation_id
            )

            if previous is None:

                previous = {}

            stage = "handle_confirmation"

            result = await handle_confirmation(
                message=message,
                token=token,
                previous_state=previous
            )

            if result is None:

                # A different request invalidates
                # the pending confirmation.

                previous["pending_confirmation_id"] = None
                previous["pending_total"] = 0
                previous["confirmation_stage"] = "none"

                stage = "run_agent"

                result = await run_agent(
                    message=message,
                    token=token,
                    user_profile=user,
                    conversation_id=conversation_id,
                    previous_state=previous
                )

            stage = "save_conversation"

            await run_in_threadpool(
                save_conversation,
                user_id,
                conversation_id,
                result
            )

        except HTTPException:

            raise

        except Exception as exc:

            (
                status_code,
                detail,
                error_code,
                headers
            ) = classify_chat_error(exc)

            # Log diagnostic metadata without exposing
            # credentials, prompts or raw provider bodies.

            logger.error(
                "CHAT ERROR | request_id=%s | "
                "stage=%s | type=%s | code=%s | "
                "upstream_status=%s",
                request_id,
                stage,
                type(exc).__name__,
                error_code,
                getattr(exc, "status_code", None)
            )

            raise HTTPException(
                status_code=status_code,
                detail={
                    "message": detail,
                    "error_code": error_code,
                    "request_id": request_id
                },
                headers=headers
            ) from None

    confirmation_stage = result.get(
        "confirmation_stage", "none"
    )

    return ChatResponse(
        conversation_id=conversation_id,

        response=result.get(
            "response", ""
        ),

        tool_trace=result.get(
            "tool_trace", []
        ),

        tool_calls=result.get(
            "tool_calls", 0
        ),

        latency_ms=round(
            (time.perf_counter() - started) * 1000,
            2
        ),

        confirmation_required=(
            confirmation_stage in {
                "awaiting_confirmation",
                "awaiting_extra_confirmation"
            }
        ),

        extra_confirmation_required=(
            confirmation_stage
            == "awaiting_extra_confirmation"
        ),

        pending_total=result.get(
            "pending_total", 0
        )
    )


@router.get("/conversations")
async def get_conversations(
    user: dict = Depends(get_current_user)
):

    conversations = await run_in_threadpool(
        list_conversations,
        user["id"]
    )

    return {
        "conversations": conversations
    }


@router.delete("/conversations/{conversation_id}")
async def remove_conversation(
    conversation_id: str,
    user: dict = Depends(get_current_user)
):

    lock = CHAT_LOCKS[
        hash(user["id"]) % len(CHAT_LOCKS)
    ]

    async with lock:

        deleted = await run_in_threadpool(
            delete_conversation,
            user["id"],
            conversation_id
        )

    if not deleted:

        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    return {
        "message": "Conversation deleted successfully"
    }
