from datetime import datetime, timezone, timedelta
from uuid import uuid4

from fastapi import HTTPException
from pymongo import ReturnDocument

from app.database import db

from app.services.cart_service import (
    get_cart_document,
    build_cart_response
)

from app.services.guardrail_service import (
    validate_budget,
    requires_extra_confirmation
)


CONFIRMATION_EXPIRY_MINUTES = 5

ORDER_STAGES = [
    "PLACED",
    "ACCEPTED",
    "PREPARING",
    "OUT_FOR_DELIVERY",
    "DELIVERED"
]

STAGE_TIMES = [0, 15, 30, 60, 120]


def utc_now():
    return datetime.now(timezone.utc)


def as_utc(value):
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def preview_order(user: dict):

    cart = get_cart_document(user["id"])

    if not cart["items"]:
        raise HTTPException(
            status_code=400,
            detail="Your cart is empty"
        )

    summary = build_cart_response(cart, user)

    validate_budget(summary["total"], user)

    confirmation_id = str(uuid4())

    expires_at = utc_now() + timedelta(
        minutes=CONFIRMATION_EXPIRY_MINUTES
    )

    confirmation = {
        "id": confirmation_id,
        "user_id": user["id"],
        "cart_version": cart["version"],
        "total": summary["total"],
        "items": summary["items"],
        "profile_snapshot": {
            key: user.get(key)
            for key in (
                "diet", "allergens", "city",
                "address", "budget", "lat", "lng"
            )
        },
        "extra_confirmation_required":
            requires_extra_confirmation(summary["total"]),
        "first_confirmed": False,
        "used": False,
        "created_at": utc_now(),
        "expires_at": expires_at
    }

    db.confirmations.delete_many({
        "user_id": user["id"]
    })

    db.confirmations.insert_one(confirmation)

    return {
        "message": "Review your order before confirming",
        "confirmation_id": confirmation_id,
        "expires_at": expires_at,
        "confirmation_required": True,
        "extra_confirmation_required":
            confirmation["extra_confirmation_required"],
        "cart": summary,
        "delivery_address": user.get("address"),
        "total": summary["total"],
        "currency": "INR"
    }


def place_order(
    confirmation_id: str,
    confirmed: bool,
    user: dict,
    extra_confirmed: bool = False
):

    if confirmed is not True:
        raise HTTPException(
            status_code=400,
            detail="Explicit user confirmation is required"
        )

    confirmation = db.confirmations.find_one({
        "id": confirmation_id,
        "user_id": user["id"],
        "used": False
    })

    if not confirmation:
        raise HTTPException(
            status_code=400,
            detail="Invalid or already used confirmation ID"
        )

    if as_utc(confirmation["expires_at"]) <= utc_now():
        raise HTTPException(
            status_code=400,
            detail="Confirmation expired. Preview again."
        )

    cart = get_cart_document(user["id"])

    if not cart["items"]:
        raise HTTPException(
            status_code=400,
            detail="Your cart is empty"
        )

    if cart["version"] != confirmation["cart_version"]:
        raise HTTPException(
            status_code=409,
            detail="Cart changed. Preview your order again."
        )

    summary = build_cart_response(cart, user)

    validate_budget(summary["total"], user)

    current_profile = {
        key: user.get(key)
        for key in confirmation["profile_snapshot"]
    }

    if current_profile != confirmation["profile_snapshot"]:
        raise HTTPException(
            status_code=409,
            detail="Profile changed. Preview your order again."
        )

    if (
        summary["total"] != confirmation["total"]
        or summary["items"] != confirmation["items"]
    ):
        raise HTTPException(
            status_code=409,
            detail="Order details changed. Preview again."
        )

    if requires_extra_confirmation(summary["total"]):

        if not confirmation["first_confirmed"]:

            result = db.confirmations.update_one(
                {
                    "id": confirmation_id,
                    "user_id": user["id"],
                    "used": False,
                    "expires_at": {"$gt": utc_now()}
                },
                {"$set": {"first_confirmed": True}}
            )

            if result.matched_count != 1:
                raise HTTPException(
                    status_code=409,
                    detail="Confirmation changed. Preview again."
                )

            return {
                "status": "EXTRA_CONFIRMATION_REQUIRED",
                "message": (
                    "Your order exceeds Rs. 2000. "
                    "Please confirm once again."
                ),
                "confirmation_id": confirmation_id,
                "total": summary["total"],
                "order_placed": False
            }

        if extra_confirmed is not True:
            raise HTTPException(
                status_code=400,
                detail="Additional confirmation is required"
            )

    order_id = "ORD-" + uuid4().hex.upper()

    order = {
        "id": order_id,
        "user_id": user["id"],
        "confirmation_id": confirmation_id,
        "restaurant_id": cart["restaurant_id"],
        "items": summary["items"],
        "total": summary["total"],
        "currency": "INR",
        "delivery_address": user.get("address"),
        "city": user["city"],
        "estimated_eta": summary["estimated_eta"],
        "status": "PLACED",
        "created_at": utc_now(),
        "updated_at": utc_now(),
        "status_history": [
            {
                "status": "PLACED",
                "timestamp": utc_now()
            }
        ]
    }

    def commit_order(session):

        profile_filter = {
            "id": user["id"],
            **confirmation["profile_snapshot"]
        }

        profile_result = db.users.update_one(
            profile_filter,
            {"$set": {"last_order_attempt": utc_now()}},
            session=session
        )

        if profile_result.matched_count != 1:
            raise HTTPException(
                status_code=409,
                detail="Profile changed. Preview again."
            )

        consumed = db.confirmations.update_one(
            {
                "id": confirmation_id,
                "user_id": user["id"],
                "used": False,
                "expires_at": {"$gt": utc_now()}
            },
            {"$set": {"used": True}},
            session=session
        )

        if consumed.matched_count != 1:
            raise HTTPException(
                status_code=409,
                detail="Confirmation is no longer valid"
            )

        cleared = db.carts.update_one(
            {
                "user_id": user["id"],
                "version": cart["version"]
            },
            {
                "$set": {
                    "items": [],
                    "restaurant_id": None,
                    "version": str(uuid4()),
                    "updated_at": utc_now()
                }
            },
            session=session
        )

        if cleared.matched_count != 1:
            raise HTTPException(
                status_code=409,
                detail="Cart changed. Preview again."
            )

        db.orders.insert_one(
            dict(order),
            session=session
        )

    with db.client.start_session() as session:
        session.with_transaction(commit_order)

    return {
        "message": "Order placed successfully",
        "order_placed": True,
        "order_id": order_id,
        "status": "PLACED",
        "total": summary["total"],
        "order": order
    }


def refresh_order_status(order: dict):

    if order["status"] in ["CANCELLED", "DELIVERED"]:
        return order

    elapsed = (
        utc_now() - as_utc(order["created_at"])
    ).total_seconds()

    current_index = ORDER_STAGES.index(
        order["status"]
    )

    target_index = max(
        index
        for index, seconds in enumerate(STAGE_TIMES)
        if max(0, elapsed) >= seconds
    )

    if target_index <= current_index:
        return order

    new_status = ORDER_STAGES[target_index]

    history = [
        {
            "status": ORDER_STAGES[index],
            "timestamp": as_utc(order["created_at"])
                + timedelta(seconds=STAGE_TIMES[index])
        }
        for index in range(
            current_index + 1,
            target_index + 1
        )
    ]

    updated = db.orders.find_one_and_update(
        {
            "id": order["id"],
            "user_id": order["user_id"],
            "status": order["status"]
        },
        {
            "$set": {
                "status": new_status,
                "updated_at": utc_now()
            },
            "$push": {
                "status_history": {
                    "$each": history
                }
            }
        },
        projection={"_id": 0},
        return_document=ReturnDocument.AFTER
    )

    if updated:
        return updated

    return db.orders.find_one(
        {
            "id": order["id"],
            "user_id": order["user_id"]
        },
        {"_id": 0}
    )


def track_order(order_id: str, user: dict):

    order = db.orders.find_one(
        {
            "id": order_id,
            "user_id": user["id"]
        },
        {"_id": 0}
    )

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    order = refresh_order_status(order)

    return {
        "order_id": order["id"],
        "status": order["status"],
        "estimated_eta": order["estimated_eta"],
        "status_history": order["status_history"],
        "order": order
    }


def cancel_order(order_id: str, user: dict):

    order = track_order(order_id, user)["order"]

    if order["status"] not in [
        "PLACED", "ACCEPTED"
    ]:
        raise HTTPException(
            status_code=400,
            detail="Order can no longer be cancelled"
        )

    updated = db.orders.find_one_and_update(
        {
            "id": order_id,
            "user_id": user["id"],
            "status": {
                "$in": ["PLACED", "ACCEPTED"]
            },
            "created_at": {
                "$gt": utc_now() - timedelta(seconds=30)
            }
        },
        {
            "$set": {
                "status": "CANCELLED",
                "updated_at": utc_now()
            },
            "$push": {
                "status_history": {
                    "status": "CANCELLED",
                    "timestamp": utc_now()
                }
            }
        },
        projection={"_id": 0},
        return_document=ReturnDocument.AFTER
    )

    if not updated:
        raise HTTPException(
            status_code=409,
            detail="Order status changed. Please retry."
        )

    return {
        "message": "Order cancelled successfully",
        "order_id": order_id,
        "status": "CANCELLED",
        "order": updated
    }


def list_orders(user: dict):

    orders = list(
        db.orders.find(
            {"user_id": user["id"]},
            {"_id": 0}
        ).sort("created_at", -1).limit(100)
    )

    orders = [
        refresh_order_status(order)
        for order in orders
    ]

    return {
        "count": len(orders),
        "orders": orders
    }
