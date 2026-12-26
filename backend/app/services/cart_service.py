from datetime import datetime, timezone
from uuid import uuid4

from fastapi import HTTPException
from pymongo.errors import DuplicateKeyError

from app.database import db

from app.services.guardrail_service import (
    validate_dish,
    validate_restaurant,
    validate_budget,
    requires_extra_confirmation
)

from app.services.delivery_service import (
    calculate_delivery_eta
)


def get_cart_document(user_id: str):

    cart = db.carts.find_one(
        {"user_id": user_id},
        {"_id": 0}
    )

    if cart:
        return cart

    return {
        "user_id": user_id,
        "restaurant_id": None,
        "items": [],
        "version": None
    }


def build_cart_response(cart: dict, user: dict):

    items = []
    total = 0
    maximum_eta = 0

    for item in cart["items"]:

        dish = db.dishes.find_one(
            {"id": item["dish_id"]},
            {"_id": 0}
        )

        if not dish:
            raise HTTPException(
                status_code=409,
                detail="A cart dish is no longer available"
            )

        restaurant = db.restaurants.find_one(
            {"id": dish["restaurant_id"]},
            {"_id": 0, "description": 0}
        )

        validate_restaurant(restaurant)
        validate_dish(dish, user)

        if restaurant["city"] != user["city"]:
            raise HTTPException(
                status_code=400,
                detail="Restaurant is outside your city"
            )

        quantity = item["quantity"]
        subtotal = dish["price"] * quantity

        delivery = calculate_delivery_eta(
            restaurant, dish, user
        )

        maximum_eta = max(
            maximum_eta,
            delivery["eta_minutes"]
        )

        total += subtotal

        items.append({
            "dish_id": dish["id"],
            "restaurant_id": restaurant["id"],
            "restaurant_name": restaurant["name"],
            "name": dish["name"],
            "price": dish["price"],
            "quantity": quantity,
            "subtotal": subtotal,
            "veg_type": dish["veg_type"],
            "allergens": dish["allergens"],
            **delivery
        })

    return {
        "user_id": user["id"],
        "restaurant_id": cart["restaurant_id"],
        "items": items,
        "item_count": sum(
            item["quantity"] for item in items
        ),
        "total": total,
        "budget": user.get("budget"),
        "within_budget": (
            user.get("budget") is None
            or total <= user["budget"]
        ),
        "estimated_eta": maximum_eta,
        "extra_confirmation_required":
            requires_extra_confirmation(total),
        "currency": "INR",
        "version": cart.get("version")
    }


def save_cart(cart: dict):

    previous_version = cart.get("version")

    cart["version"] = str(uuid4())
    cart["updated_at"] = datetime.now(timezone.utc)

    try:
        if previous_version is None:

            db.carts.insert_one(dict(cart))

        else:

            result = db.carts.update_one(
                {
                    "user_id": cart["user_id"],
                    "version": previous_version
                },
                {"$set": cart}
            )

            if result.matched_count != 1:
                raise HTTPException(
                    status_code=409,
                    detail="Cart changed. Please retry."
                )

    except DuplicateKeyError:
        raise HTTPException(
            status_code=409,
            detail="Cart changed. Please retry."
        )

    db.confirmations.delete_many({
        "user_id": cart["user_id"]
    })


def view_cart(user: dict):

    cart = get_cart_document(user["id"])

    return build_cart_response(cart, user)


def add_to_cart(
    dish_id: str,
    quantity: int,
    user: dict
):

    if not 1 <= quantity <= 20:
        raise HTTPException(
            status_code=422,
            detail="Quantity must be between 1 and 20"
        )

    dish = db.dishes.find_one(
        {"id": dish_id},
        {"_id": 0}
    )

    if not dish:
        raise HTTPException(
            status_code=404,
            detail="Dish not found"
        )

    restaurant = db.restaurants.find_one(
        {"id": dish["restaurant_id"]},
        {"_id": 0, "description": 0}
    )

    validate_restaurant(restaurant)
    validate_dish(dish, user)

    if restaurant["city"] != user["city"]:
        raise HTTPException(
            status_code=400,
            detail="Restaurant is outside your city"
        )

    cart = get_cart_document(user["id"])

    if (
        cart["items"]
        and cart["restaurant_id"] != restaurant["id"]
    ):
        raise HTTPException(
            status_code=409,
            detail=(
                "Cart contains items from another restaurant. "
                "Clear the cart before switching restaurants."
            )
        )

    cart["restaurant_id"] = restaurant["id"]

    existing_item = next(
        (
            item for item in cart["items"]
            if item["dish_id"] == dish_id
        ),
        None
    )

    if existing_item:

        new_quantity = (
            existing_item["quantity"] + quantity
        )

        if new_quantity > 20:
            raise HTTPException(
                status_code=400,
                detail="Maximum quantity per dish is 20"
            )

        existing_item["quantity"] = new_quantity

    else:

        cart["items"].append({
            "dish_id": dish_id,
            "quantity": quantity
        })

    response = build_cart_response(cart, user)

    validate_budget(response["total"], user)

    save_cart(cart)

    response["version"] = cart["version"]

    return {
        "message": "Item added to cart successfully",
        "cart": response
    }


def update_cart(
    dish_id: str,
    quantity: int,
    user: dict
):

    if not 0 <= quantity <= 20:
        raise HTTPException(
            status_code=422,
            detail="Quantity must be between 0 and 20"
        )

    cart = get_cart_document(user["id"])

    existing_item = next(
        (
            item for item in cart["items"]
            if item["dish_id"] == dish_id
        ),
        None
    )

    if not existing_item:
        raise HTTPException(
            status_code=404,
            detail="Dish not found in cart"
        )

    if quantity == 0:

        cart["items"] = [
            item for item in cart["items"]
            if item["dish_id"] != dish_id
        ]

    else:

        existing_item["quantity"] = quantity

    if not cart["items"]:
        cart["restaurant_id"] = None

    response = build_cart_response(cart, user)

    validate_budget(response["total"], user)

    save_cart(cart)

    response["version"] = cart["version"]

    return {
        "message": "Cart updated successfully",
        "cart": response
    }


def clear_cart(user: dict):

    cart = get_cart_document(user["id"])

    cart["items"] = []
    cart["restaurant_id"] = None

    save_cart(cart)

    return {
        "message": "Cart cleared successfully",
        "cart": build_cart_response(cart, user)
    }
