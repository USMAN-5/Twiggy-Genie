from pydantic import BaseModel, Field


class RestaurantSearch(BaseModel):
    cuisine: str | None = None
    query: str | None = None
    veg_only: bool = False

    min_rating: float = Field(
        default=0, ge=0, le=5
    )

    max_price: int | None = Field(
        default=None, gt=0
    )

    max_eta: int | None = Field(
        default=None, gt=0
    )

    min_spice_level: int = Field(
        default=1, ge=1, le=5
    )

    max_spice_level: int = Field(
        default=5, ge=1, le=5
    )

    limit: int = Field(
        default=10, ge=1, le=50
    )


class CartItemRequest(BaseModel):
    dish_id: str
    quantity: int = Field(default=1, ge=1, le=20)


class CartUpdateRequest(BaseModel):
    dish_id: str
    quantity: int = Field(ge=0, le=20)


class PlaceOrderRequest(BaseModel):
    confirmation_id: str
    confirmed: bool = False
    extra_confirmed: bool = False

