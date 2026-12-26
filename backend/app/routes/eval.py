from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter

from app.database import db
from app.schemas.user import EvalProfile
from app.services.auth_service import create_access_token


router = APIRouter(
    prefix="/api/eval",
    tags=["Evaluation"]
)


@router.post("/token")
def generate_eval_token(profile: EvalProfile):

    user_id = str(uuid4())

    user = profile.model_dump()

    user.update({
        "id": user_id,
        "name": "Evaluation User",
        "email": f"eval-{user_id}@example.invalid",
        "allergens": sorted({
            a.strip().lower()
            for a in profile.allergens
            if a.strip()
        }),
        "is_eval_user": True,
        "created_at": datetime.now(timezone.utc)
    })

    db.users.insert_one(user)

    return {
        "token": create_access_token(user_id)
    }
