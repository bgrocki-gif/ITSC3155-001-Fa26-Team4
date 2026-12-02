from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, model_validator
from .order_item import OrderItem


class OrderType(str, Enum):
    TAKEOUT = "TAKEOUT"
    DELIVERY = "DELIVERY"


class OrderLine(BaseModel):
    item_id: int
    quantity: int = Field(gt=0)


class OrderCreate(BaseModel):
    # An account is optional: guests just give a name and phone number
    user_id: Optional[int] = None
    customer_name: str
    customer_phone: str
    order_type: OrderType = OrderType.TAKEOUT
    delivery_address: Optional[str] = None
    promo_code: Optional[str] = None
    items: list[OrderLine] = Field(min_length=1)

    @model_validator(mode="after")
    def check_delivery_address(self):
        if self.order_type == OrderType.DELIVERY and not self.delivery_address:
            raise ValueError("delivery_address is required for DELIVERY orders")
        return self


class OrderUpdate(BaseModel):
    promo_id: Optional[int] = None
    status: Optional[str] = None
    order_type: Optional[OrderType] = None
    delivery_address: Optional[str] = None
    total: Optional[float] = None


class Order(BaseModel):
    order_id: int
    user_id: Optional[int] = None
    promo_id: Optional[int] = None
    customer_name: Optional[str] = None
    customer_phone: Optional[str] = None
    delivery_address: Optional[str] = None
    tracking_number: str
    status: str
    order_type: str
    total: float
    order_date: datetime
    order_details: list[OrderItem] = []

    model_config = ConfigDict(from_attributes=True)


class OrderTracking(BaseModel):
    tracking_number: str
    status: str
    order_type: str
    order_date: datetime
    total: float
    order_details: list[OrderItem] = []

    model_config = ConfigDict(from_attributes=True)
