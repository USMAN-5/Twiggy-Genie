from fastapi import APIRouter, Depends

from app.database import db
from app.schemas.user import UserProfile
from app.services.auth_service import get_current_user


router = APIRouter(
    prefix="/api/profile",
    tags=["User Profile"]
)


@router.get("")
def get_profile(
    user: dict = Depends(get_current_user)
):
    return user


@router.put("")
def update_profile(
    payload: UserProfile,
    user: dict = Depends(get_current_user)
):
    updated_profile = payload.model_dump()

    updated_profile["allergens"] = sorted({
        a.strip().lower()
        for a in payload.allergens
        if a.strip()
    })

    db.users.update_one(
        {"id": user["id"]},
        {"$set": updated_profile}
    )

    # Previously generated confirmations must
    # not survive a change in user constraints.
    db.confirmations.delete_many({
        "user_id": user["id"]
    })

    updated_user = db.users.find_one(
        {"id": user["id"]},
        {"_id": 0, "password_hash": 0}
    )

    return {
        "message": "Profile updated successfully",
        "profile": updated_user
    }
