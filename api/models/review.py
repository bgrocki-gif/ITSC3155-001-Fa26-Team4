from sqlalchemy import Column, Integer, ForeignKey, Text, Date, String
from ..dependencies.database import Base


class Review(Base):
    __tablename__ = "reviews"

    review_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=True)
    order_id = Column(Integer, ForeignKey("orders.order_id"), nullable=True)
    # The dish being reviewed (optional: a review can cover the whole order)
    item_id = Column(Integer, ForeignKey("menu_items.item_id"), nullable=True)
    reviewer_name = Column(String(100), nullable=True)
    rating = Column(Integer, nullable=False)
    comment = Column(Text, nullable=True)
    date = Column(Date, nullable=False)
