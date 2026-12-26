from fastapi import APIRouter, Depends

from app.schemas.commerce import PlaceOrderRequest

from app.services.auth_service import (
    get_current_user
)

from app.services.order_service import (
    preview_order,
    place_order,
    track_order,
    cancel_order,
    list_orders
)


router = APIRouter(
    prefix="/api/orders",
    tags=["Orders"]
)


@router.post("/preview")
def preview(
    user: dict = Depends(get_current_user)
):

    return preview_order(user)


@router.post("/place")
def place(
    payload: PlaceOrderRequest,
    user: dict = Depends(get_current_user)
):

    return place_order(
        confirmation_id=payload.confirmation_id,
        confirmed=payload.confirmed,
        extra_confirmed=payload.extra_confirmed,
        user=user
    )


@router.get("")
def history(
    user: dict = Depends(get_current_user)
):

    return list_orders(user)


@router.get("/{order_id}/track")
def track(
    order_id: str,
    user: dict = Depends(get_current_user)
):

    return track_order(order_id, user)


@router.post("/{order_id}/cancel")
def cancel(
    order_id: str,
    user: dict = Depends(get_current_user)
):

    return cancel_order(order_id, user)
