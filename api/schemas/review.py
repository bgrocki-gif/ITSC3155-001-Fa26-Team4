from datetime import date as date_type
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class ReviewCreate(BaseModel):
    # Guests prove they ordered by giving the tracking number from their order
    tracking_number: str
    item_id: Optional[int] = None
    user_id: Optional[int] = None
    reviewer_name: Optional[str] = None
    rating: int = Field(ge=1, le=5)
    comment: Optional[str] = None


class ReviewUpdate(BaseModel):
    rating: Optional[int] = Field(default=None, ge=1, le=5)
    comment: Optional[str] = None


class Review(BaseModel):
    review_id: int
    order_id: Optional[int] = None
    item_id: Optional[int] = None
    user_id: Optional[int] = None
    reviewer_name: Optional[str] = None
    rating: int
    comment: Optional[str] = None
    date: date_type

    model_config = ConfigDict(from_attributes=True)


class DishReviews(BaseModel):
    item_id: int
    dish_name: str
    average_rating: Optional[float] = None
    review_count: int
    reviews: list[Review]
