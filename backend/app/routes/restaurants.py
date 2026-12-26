from fastapi import APIRouter, Depends

from app.schemas.commerce import RestaurantSearch

from app.services.auth_service import (
    get_current_user
)

from app.services.restaurant_service import (
    search_restaurants,
    get_menu
)


router = APIRouter(
    prefix="/api/restaurants",
    tags=["Restaurants"]
)


@router.get("/search")
def search(
    filters: RestaurantSearch = Depends(),
    user: dict = Depends(get_current_user)
):

    return search_restaurants(
        filters, user
    )


@router.get("/{restaurant_id}/menu")
def restaurant_menu(
    restaurant_id: str,
    user: dict = Depends(get_current_user)
):

    return get_menu(
        restaurant_id, user
    )
