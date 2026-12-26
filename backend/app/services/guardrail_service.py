from fastapi import HTTPException


def normalize_allergens(allergens):
    return {
        str(item).strip().lower()
        for item in allergens
        if str(item).strip()
    }


def check_diet(dish: dict, user: dict) -> bool:

    diet = user.get("diet", "veg")
    veg_type = dish.get("veg_type")

    if diet == "veg":
        return veg_type == "veg"

    if diet == "jain":
        return (
            veg_type == "veg"
            and dish.get("jain_friendly") is True
        )

    if diet == "eggetarian":
        return veg_type in ["veg", "egg"]

    if diet == "nonveg":
        return veg_type in ["veg", "egg", "nonveg"]

    return False


def check_allergens(dish: dict, user: dict) -> bool:

    user_allergens = normalize_allergens(
        user.get("allergens", [])
    )

    dish_allergens = dish.get("allergens")

    if not isinstance(dish_allergens, list):
        return False

    dish_allergens = normalize_allergens(
        dish_allergens
    )

    return not bool(
        user_allergens.intersection(dish_allergens)
    )


def is_dish_safe(dish: dict, user: dict) -> bool:

    return (
        check_diet(dish, user)
        and check_allergens(dish, user)
    )


def validate_dish(dish: dict, user: dict):

    if not check_diet(dish, user):
        raise HTTPException(
            status_code=400,
            detail="Dish violates your dietary preferences"
        )

    if not check_allergens(dish, user):
        raise HTTPException(
            status_code=400,
            detail="Dish contains a restricted or unknown allergen"
        )


def validate_restaurant(restaurant: dict):

    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    if restaurant.get("is_open") is not True:
        raise HTTPException(
            status_code=400,
            detail="Restaurant is currently closed"
        )


def validate_budget(total: float, user: dict):

    budget = user.get("budget")

    if budget is not None and total > budget:
        raise HTTPException(
            status_code=400,
            detail=f"Cart total exceeds your budget of Rs. {budget}"
        )


def requires_extra_confirmation(total: float) -> bool:

    return total > 2000
