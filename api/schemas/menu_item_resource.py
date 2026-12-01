from typing import Optional
from pydantic import BaseModel, ConfigDict

class MenuItemResourceBase(BaseModel):
    item_id: int
    resource_id: int
    quantity_required: float

class MenuItemResourceCreate(MenuItemResourceBase):
    pass

class MenuItemResourceUpdate(BaseModel):
    item_id: Optional[int] = None
    resource_id: Optional[int] = None
    quantity_required: Optional[float] = None


class MenuItemResource(MenuItemResourceBase):
    id: int
    model_config = ConfigDict(from_attributes=True)