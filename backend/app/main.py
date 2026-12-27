from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pymongo.errors import PyMongoError

from app.routes import auth, profile, eval, restaurants, cart, orders
from app.config import settings
from app.database import connect_db, close_db, db
from app.mcp.server import mcp, mcp_app
from app.mcp.auth import MCPAuthMiddleware
from app.routes import chat



@asynccontextmanager
async def lifespan(app: FastAPI):

    connect_db()

    try:

        db.users.create_index("id", unique=True)
        db.users.create_index("email", unique=True)

        db.carts.create_index(
            "user_id", unique=True
        )

        db.confirmations.create_index("user_id")

        db.confirmations.create_index(
            "id", unique=True
        )

        db.confirmations.create_index(
            "expires_at",
            expireAfterSeconds=0
        )

        db.orders.create_index(
            "id", unique=True
        )

        db.orders.create_index(
            "confirmation_id", unique=True
        )

        db.conversations.create_index(
        [
        ("user_id", 1),
        ("conversation_id", 1)
        ],
        unique=True
        )

        db.conversations.create_index(
        [
        ("user_id", 1),
        ("updated_at", -1)
        ]
       )

        db.orders.create_index([
            ("user_id", 1),
            ("created_at", -1)
        ])

        async with mcp.session_manager.run():
            yield

    finally:
        close_db()


app = FastAPI(
    title="Twiggy Genie API",
    description="AI-powered food ordering platform using MCP",
    version="1.0.0",
    lifespan=lifespan
)


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Register API routers
app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(eval.router)
app.include_router(restaurants.router)
app.include_router(cart.router)
app.include_router(orders.router)
app.include_router(chat.router)


# Home endpoint
@app.get("/")
def root():
    return {
        "application": "Twiggy Genie",
        "version": "1.0.0",
        "status": "running",
        "message": "Welcome to Twiggy Genie API"
    }


# Database health check
@app.get("/api/health")
def health_check():
    try:
        db.command("ping")

        return {
            "status": "healthy",
            "database": "connected",
            "restaurants": db.restaurants.count_documents({}),
            "dishes": db.dishes.count_documents({})
        }

    except PyMongoError:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )

app.mount(
    "/",
    MCPAuthMiddleware(mcp_app)
)