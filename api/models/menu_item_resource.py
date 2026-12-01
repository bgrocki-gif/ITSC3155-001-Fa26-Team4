from sqlalchemy import Column, Integer, ForeignKey, Numeric
from ..dependencies.database import Base


class MenuItemResource(Base):
    __tablename__ = "menu_item_resources"
    id = Column(Integer, primary_key=True, index=True)
    item_id = Column(Integer, ForeignKey("menu_items.item_id"), nullable=False)
    resource_id = Column(Integer, ForeignKey("resources.resource_id"), nullable=False)
    quantity_required = Column(Numeric(10, 2), nullable=False)