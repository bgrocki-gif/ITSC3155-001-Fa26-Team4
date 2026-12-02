from datetime import date

from fastapi import HTTPException, Response, status
from sqlalchemy import asc, func, or_
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from ..models import menu_item as menu_item_model
from ..models import order as order_model
from ..models import order_item as order_item_model
from ..models import review as model


# CREATE (rate a dish from an order, identified by its tracking number)
def create(db: Session, request):
    try:
        order = (
            db.query(order_model.Order)
            .filter(order_model.Order.tracking_number == request.tracking_number)
            .first()
        )
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No order found with that tracking number!",
            )

        if request.item_id is not None:
            ordered = (
                db.query(order_item_model.OrderItem)
                .filter(
                    order_item_model.OrderItem.order_id == order.order_id,
                    order_item_model.OrderItem.item_id == request.item_id,
                )
                .first()
            )
            if not ordered:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="You can only review dishes that were part of this order!",
                )

        new_review = model.Review(
            user_id=request.user_id if request.user_id is not None else order.user_id,
            order_id=order.order_id,
            item_id=request.item_id,
            reviewer_name=request.reviewer_name or order.customer_name,
            rating=request.rating,
            comment=request.comment,
            date=date.today(),
        )

        db.add(new_review)
        db.commit()
        db.refresh(new_review)

    except HTTPException:
        db.rollback()
        raise
    except SQLAlchemyError as e:
        db.rollback()
        error = str(e.__dict__.get("orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error,
        )

    return new_review


# READ REVIEWS FOR ONE DISH (shared with other customers)
def read_for_dish(db: Session, item_id: int):
    try:
        dish = (
            db.query(menu_item_model.MenuItem)
            .filter(menu_item_model.MenuItem.item_id == item_id)
            .first()
        )
        if not dish:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Menu item not found!",
            )

        reviews = (
            db.query(model.Review)
            .filter(model.Review.item_id == item_id)
            .order_by(model.Review.review_id.desc())
            .all()
        )

    except HTTPException:
        raise
    except SQLAlchemyError as e:
        error = str(e.__dict__.get("orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error,
        )

    average = (
        round(sum(r.rating for r in reviews) / len(reviews), 2) if reviews else None
    )
    return {
        "item_id": dish.item_id,
        "dish_name": dish.name,
        "average_rating": average,
        "review_count": len(reviews),
        "reviews": reviews,
    }


# READ ALL
def read_all(db: Session):
    try:
        result = db.query(model.Review).all()

    except SQLAlchemyError as e:
        error = str(e.__dict__.get("orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error,
        )

    return result


# READ ONE
def read_one(db: Session, review_id: int):
    try:
        review = (
            db.query(model.Review)
            .filter(model.Review.review_id == review_id)
            .first()
        )

        if not review:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Review not found!",
            )

    except HTTPException:
        raise
    except SQLAlchemyError as e:
        error = str(e.__dict__.get("orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error,
        )

    return review


# LESS POPULAR DISHES, COMPLAINTS & DISSATISFACTION REASONS
def dissatisfaction_insights(db: Session, max_rating: float = 3.0, limit: int = 10):
    try:
        least_popular_rows = (
            db.query(
                menu_item_model.MenuItem.item_id,
                menu_item_model.MenuItem.name,
                func.coalesce(func.sum(order_item_model.OrderItem.quantity), 0).label(
                    "total_ordered"
                ),
            )
            .outerjoin(
                order_item_model.OrderItem,
                menu_item_model.MenuItem.item_id
                == order_item_model.OrderItem.item_id,
            )
            .group_by(
                menu_item_model.MenuItem.item_id,
                menu_item_model.MenuItem.name,
            )
            .order_by(asc("total_ordered"))
            .limit(limit)
            .all()
        )

        low_rated_rows = (
            db.query(
                menu_item_model.MenuItem.item_id,
                menu_item_model.MenuItem.name,
                func.avg(model.Review.rating).label("avg_rating"),
                func.count(model.Review.review_id).label("complaint_count"),
            )
            .join(
                order_item_model.OrderItem,
                menu_item_model.MenuItem.item_id
                == order_item_model.OrderItem.item_id,
            )
            .join(
                model.Review,
                order_item_model.OrderItem.order_id == model.Review.order_id,
            )
            .filter(
                model.Review.rating <= max_rating,
                # A review about a specific dish only counts against that dish
                or_(
                    model.Review.item_id.is_(None),
                    model.Review.item_id == order_item_model.OrderItem.item_id,
                ),
            )
            .group_by(
                menu_item_model.MenuItem.item_id,
                menu_item_model.MenuItem.name,
            )
            .order_by(asc("avg_rating"))
            .limit(limit)
            .all()
        )

        complaint_reviews = (
            db.query(model.Review, order_model.Order.tracking_number)
            .outerjoin(
                order_model.Order,
                model.Review.order_id == order_model.Order.order_id,
            )
            .filter(model.Review.rating <= max_rating)
            .order_by(model.Review.review_id.desc())
            .all()
        )

    except SQLAlchemyError as e:
        error = str(e.__dict__.get("orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error,
        )

    return {
        "less_popular_dishes": [
            {
                "menu_item_id": row.item_id,
                "dish_name": row.name,
                "total_ordered": int(row.total_ordered),
            }
            for row in least_popular_rows
        ],
        "dishes_with_complaints": [
            {
                "menu_item_id": row.item_id,
                "dish_name": row.name,
                "avg_complaint_rating": round(float(row.avg_rating), 2),
                "complaint_count": int(row.complaint_count),
            }
            for row in low_rated_rows
        ],
        "dissatisfaction_reasons": [
            {
                "review_id": rev.review_id,
                "order_id": rev.order_id,
                "tracking_number": tracking_number,
                "rating": float(rev.rating) if rev.rating is not None else None,
                "reason": rev.comment,
                "date": rev.date,
            }
            for rev, tracking_number in complaint_reviews
        ],
    }


# UPDATE
def update(db: Session, review_id: int, request):
    try:
        review = db.query(model.Review).filter(
            model.Review.review_id == review_id
        )

        if not review.first():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Review not found!",
            )

        update_data = request.model_dump(exclude_unset=True)
        review.update(update_data, synchronize_session=False)
        db.commit()

    except HTTPException:
        raise
    except SQLAlchemyError as e:
        db.rollback()
        error = str(e.__dict__.get("orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error,
        )

    return review.first()


# DELETE
def delete(db: Session, review_id: int):
    try:
        review = db.query(model.Review).filter(
            model.Review.review_id == review_id
        )

        if not review.first():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Review not found!",
            )

        review.delete(synchronize_session=False)
        db.commit()

    except HTTPException:
        raise
    except SQLAlchemyError as e:
        db.rollback()
        error = str(e.__dict__.get("orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error,
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
