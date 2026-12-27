from contextvars import ContextVar

from fastapi import HTTPException
from starlette.responses import JSONResponse
from starlette.concurrency import run_in_threadpool

from app.database import db
from app.services.auth_service import decode_access_token


current_mcp_user: ContextVar = ContextVar(
    "current_mcp_user",
    default=None
)


def authenticate_token(token: str):

    user_id = decode_access_token(token)

    user = db.users.find_one(
        {"id": user_id},
        {
            "_id": 0,
            "password_hash": 0
        }
    )

    if not user:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )

    return user


def get_mcp_user():

    user = current_mcp_user.get()

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="MCP authentication required"
        )

    return user


class MCPAuthMiddleware:

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):

        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        headers = dict(scope.get("headers", []))

        authorization = headers.get(
            b"authorization", b""
        ).decode("latin-1")

        scheme, _, token = authorization.partition(" ")

        if scheme.lower() != "bearer" or not token.strip():

            response = JSONResponse(
                {"detail": "Bearer token required"},
                status_code=401,
                headers={"WWW-Authenticate": "Bearer"}
            )

            await response(scope, receive, send)
            return

        try:

            user = await run_in_threadpool(
                authenticate_token,
                token.strip()
            )

        except HTTPException:

            response = JSONResponse(
                {"detail": "Invalid or expired token"},
                status_code=401,
                headers={"WWW-Authenticate": "Bearer"}
            )

            await response(scope, receive, send)
            return

        context_token = current_mcp_user.set(user)

        try:
            await self.app(scope, receive, send)

        finally:
            current_mcp_user.reset(context_token)
