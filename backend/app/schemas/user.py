from typing import Literal

from pydantic import BaseModel, EmailStr, Field


DietType = Literal[
    "veg",
    "jain",
    "eggetarian",
    "nonveg"
]

CityType = Literal[
    "Bengaluru",
    "Mumbai",
    "Delhi",
    "Hyderabad",
    "Chennai",
    "Pune"
]


class UserProfile(BaseModel):
    diet: DietType = "veg"
    allergens: list[str] = Field(default_factory=list)
    city: CityType = "Bengaluru"
    address: str = ""
    budget: int = Field(default=500, gt=0)
    lat: float | None = Field(default=None, ge=-90, le=90)
    lng: float | None = Field(default=None, ge=-180, le=180)


class UserSignup(UserProfile):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(max_length=128)


class TokenResponse(BaseModel):
    token: str
    token_type: str = "bearer"


class EvalProfile(UserProfile):
    pass
