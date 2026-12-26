from fastapi import APIRouter, Depends

from app.schemas.commerce import (
    CartItemRequest,
    CartUpdateRequest
)

from app.services.auth_service import (
    get_current_user
)

from app.services.cart_service import (
    add_to_cart,
    view_cart,
    update_cart,
    clear_cart
)


router = APIRouter(
    prefix="/api/cart",
    tags=["Cart"]
)


@router.post("/add")
def add_item(
    payload: CartItemRequest,
    user: dict = Depends(get_current_user)
):

    return add_to_cart(
        payload.dish_id,
        payload.quantity,
        user
    )


@router.get("")
def get_cart(
    user: dict = Depends(get_current_user)
):

    return view_cart(user)


@router.put("/update")
def update_item(
    payload: CartUpdateRequest,
    user: dict = Depends(get_current_user)
):

    return update_cart(
        payload.dish_id,
        payload.quantity,
        user
    )


@router.delete("/clear")
def remove_all_items(
    user: dict = Depends(get_current_user)
):

    return clear_cart(user)
