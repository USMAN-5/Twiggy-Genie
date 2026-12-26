import re

from fastapi import HTTPException

from app.database import db
from app.schemas.commerce import RestaurantSearch

from app.services.guardrail_service import (
    is_dish_safe
)

from app.services.delivery_service import (
    calculate_delivery_eta
)


def search_restaurants(
    filters: RestaurantSearch,
    user: dict
):

    if filters.min_spice_level > filters.max_spice_level:
        raise HTTPException(
            status_code=422,
            detail="Invalid spice level range"
        )

    restaurant_query = {
        "city": user["city"],
        "is_open": True,
        "rating": {
            "$gte": filters.min_rating
        }
    }

    if filters.cuisine:
        restaurant_query["cuisine"] = {
            "$regex": re.escape(filters.cuisine),
            "$options": "i"
        }

    restaurants = list(
        db.restaurants.find(
            restaurant_query,
            {"_id": 0, "description": 0}
        )
    )

    if not restaurants:
        return {
            "count": 0,
            "restaurants": []
        }

    restaurant_ids = [
        restaurant["id"]
        for restaurant in restaurants
    ]

    dish_query = {
        "restaurant_id": {
            "$in": restaurant_ids
        },
        "spice_level": {
            "$gte": filters.min_spice_level,
            "$lte": filters.max_spice_level
        }
    }

    budget = user.get("budget")

    if filters.max_price is not None:
        budget = (
            min(budget, filters.max_price)
            if budget is not None
            else filters.max_price
        )

    if budget is not None:
        dish_query["price"] = {
            "$lte": budget
        }

    if filters.veg_only:
        dish_query["veg_type"] = "veg"

    dishes = list(
        db.dishes.find(
            dish_query,
            {"_id": 0}
        )
    )

    dishes_by_restaurant = {}

    for dish in dishes:

        if not is_dish_safe(dish, user):
            continue

        dishes_by_restaurant.setdefault(
            dish["restaurant_id"], []
        ).append(dish)

    results = []

    for restaurant in restaurants:

        matching_dishes = []

        for dish in dishes_by_restaurant.get(
            restaurant["id"], []
        ):

            if filters.query:

                keyword = filters.query.lower()

                searchable_text = (
                    restaurant["name"] + " "
                    + restaurant["cuisine"] + " "
                    + dish["name"]
                ).lower()

                if keyword not in searchable_text:
                    continue

            delivery = calculate_delivery_eta(
                restaurant, dish, user
            )

            if (
                filters.max_eta is not None
                and delivery["eta_minutes"] > filters.max_eta
            ):
                continue

            matching_dishes.append({
                **dish,
                **delivery
            })

        if not matching_dishes:
            continue

        matching_dishes.sort(
            key=lambda item: (
                item["eta_minutes"],
                -item["rating"],
                item["price"]
            )
        )

        results.append({
            **restaurant,
            "matching_dishes_count": len(
                matching_dishes
            ),
            "minimum_price": min(
                dish["price"]
                for dish in matching_dishes
            ),
            "estimated_eta": min(
                dish["eta_minutes"]
                for dish in matching_dishes
            ),
            "recommended_dishes": matching_dishes[:5]
        })

    results.sort(
        key=lambda item: (
            -item["rating"],
            item["estimated_eta"],
            item["minimum_price"]
        )
    )

    limited_results = results[:filters.limit]

    return {
        "count": len(limited_results),
        "total_matches": len(results),
        "restaurants": limited_results
    }


def get_menu(
    restaurant_id: str,
    user: dict
):

    restaurant = db.restaurants.find_one(
        {
            "id": restaurant_id,
            "city": user["city"]
        },
        {
            "_id": 0,
            "description": 0
        }
    )

    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found in your city"
        )

    dishes = list(
        db.dishes.find(
            {"restaurant_id": restaurant_id},
            {"_id": 0}
        )
    )

    safe_dishes = []

    for dish in dishes:

        if not is_dish_safe(dish, user):
            continue

        delivery = calculate_delivery_eta(
            restaurant, dish, user
        )

        safe_dishes.append({
            **dish,
            **delivery
        })

    safe_dishes.sort(
        key=lambda item: item["price"]
    )

    return {
        "restaurant": restaurant,
        "total_menu_items": len(dishes),
        "safe_menu_items": len(safe_dishes),
        "can_order": restaurant["is_open"],
        "dishes": safe_dishes
    }
