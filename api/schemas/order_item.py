from typing import Optional
from pydantic import BaseModel, ConfigDict
from .menu_item import MenuItem

class OrderItemBase(BaseModel):
    order_id: int
    item_id: int
    quantity: int
    subtotal: float

class OrderItemCreate(OrderItemBase):
    pass

class OrderItemUpdate(BaseModel):
    order_id: Optional[int] = None
    item_id: Optional[int] = None
    quantity: Optional[int] = None
    subtotal: Optional[float] = None

class OrderItem(OrderItemBase):
    order_item_id: int
    menu_item: Optional[MenuItem] = None

    model_config = ConfigDict(from_attributes=True)