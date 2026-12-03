from typing import Optional
from pydantic import BaseModel
from datetime import datetime

class PaymentBase(BaseModel):
    order: int
    amount: float
    method: str
    card_info: Optional[str] = None
    status: str = "PENDING"


class PaymentCreate(PaymentBase):
    pass

class PaymentUpdate(BaseModel):
    card_info: Optional[str] = None
    method: Optional[str] = None
    status: Optional[str] = None
    amount: Optional[float] = None

class Payment(PaymentBase):
    payment_id: int
    created_at: datetime


    model_config = {"from_attributes": True}