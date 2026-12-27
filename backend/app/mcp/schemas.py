from typing import Any

from pydantic import BaseModel


class SearchResult(BaseModel):
    count: int
    total_matches: int = 0
    restaurants: list[dict[str, Any]]


class MenuResult(BaseModel):
    restaurant: dict[str, Any]
    total_menu_items: int
    safe_menu_items: int
    can_order: bool
    dishes: list[dict[str, Any]]


class CartResult(BaseModel):
    user_id: str
    restaurant_id: str | None
    items: list[dict[str, Any]]
    item_count: int
    total: float
    budget: int | None
    within_budget: bool
    estimated_eta: int
    extra_confirmation_required: bool
    currency: str
    version: str | None


class CartMutationResult(BaseModel):
    message: str
    cart: CartResult


class PreviewResult(BaseModel):
    message: str
    confirmation_id: str
    expires_at: str
    confirmation_required: bool
    extra_confirmation_required: bool
    cart: CartResult
    delivery_address: str | None = None
    total: float
    currency: str


class PlaceOrderResult(BaseModel):
    message: str
    order_placed: bool
    status: str
    total: float
    order_id: str | None = None
    confirmation_id: str | None = None
    order: dict[str, Any] | None = None


class TrackingResult(BaseModel):
    order_id: str
    status: str
    estimated_eta: int
    status_history: list[dict[str, Any]]
    order: dict[str, Any]


class CancelResult(BaseModel):
    message: str
    order_id: str
    status: str
    order: dict[str, Any]
