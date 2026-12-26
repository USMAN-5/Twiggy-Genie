from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pymongo.errors import PyMongoError

from app.routes import auth, profile, eval, restaurants, cart
from app.config import settings
from app.database import connect_db, close_db, db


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
