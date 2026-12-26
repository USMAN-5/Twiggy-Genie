from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from pymongo.errors import DuplicateKeyError

from app.database import db

from app.schemas.user import (
    UserSignup,
    UserLogin,
    TokenResponse
)

from app.services.auth_service import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user
)


router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)


@router.post(
    "/signup",
    status_code=201,
    response_model=TokenResponse
)
def signup(payload: UserSignup):

    email = str(payload.email).lower()

    if db.users.find_one({"email": email}):
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    user_id = str(uuid4())

    user = payload.model_dump(
        exclude={"password"}
    )

    user.update({
        "id": user_id,
        "email": email,
        "password_hash": hash_password(
            payload.password
        ),
        "allergens": sorted({
            a.strip().lower()
            for a in payload.allergens
            if a.strip()
        }),
        "is_eval_user": False,
        "created_at": datetime.now(timezone.utc)
    })

    try:
        db.users.insert_one(user)

    except DuplicateKeyError:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    return {
        "token": create_access_token(user_id),
        "token_type": "bearer"
    }


@router.post(
    "/login",
    response_model=TokenResponse
)
def login(payload: UserLogin):

    user = db.users.find_one({
        "email": str(payload.email).lower(),
        "is_eval_user": False
    })

    if not user or not verify_password(
        payload.password,
        user["password_hash"]
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    return {
        "token": create_access_token(user["id"]),
        "token_type": "bearer"
    }


@router.get("/me")
def get_me(
    user: dict = Depends(get_current_user)
):
    return user
