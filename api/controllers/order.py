from datetime import date, datetime, time
from typing import Optional
from fastapi import HTTPException, Response, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from ..models import menu_item as menu_item_model
from ..models import order as model
from ..models import order_item as order_item_model
from ..models import payment as payment_model


# CREATE
def create(db: Session, request):
    new_order = model.Order(
        user_id=request.user_id,
        promo_id=request.promo_id,
        order_date=request.order_date,
        status=request.status,
        order_type=request.order_type,
        total=request.total,
        tracking_number=request.tracking_number,
    )

    try:
        db.add(new_order)
        db.commit()
        db.refresh(new_order)

    except SQLAlchemyError as e:
        db.rollback()
        error = str(e.__dict__.get("orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error,
        )

    return new_order


# READ ALL
def read_all(db: Session):
    try:
        result = db.query(model.Order).all()

    except SQLAlchemyError as e:
        error = str(e.__dict__.get("orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error,
        )

    return result


# READ ONE
def read_one(db: Session, order_id: int):
    try:
        order = (
            db.query(model.Order)
            .filter(model.Order.order_id == order_id)
            .first()
        )

        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Order not found!",
            )

    except HTTPException:
        raise
    except SQLAlchemyError as e:
        error = str(e.__dict__.get("orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error,
        )

    return order


# READ ORDER DETAILS (ORDER + ITEMS + PAYMENTS)
def read_details(db: Session, order_id: int):
    try:
        order = (
            db.query(model.Order)
            .filter(model.Order.order_id == order_id)
            .first()
        )

        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Order not found!",
            )

        items = (
            db.query(order_item_model.OrderItem)
            .filter(order_item_model.OrderItem.order_id == order_id)
            .all()
        )

        detailed_items = []
        for item in items:
            dish = (
                db.query(menu_item_model.MenuItem)
                .filter(menu_item_model.MenuItem.menu_item_id == item.menu_item_id)
                .first()
            )
            detailed_items.append(
                {
                    "order_item": item,
                    "dish_name": getattr(dish, "name", None),
                }
            )

        payments = (
            db.query(payment_model.Payment)
            .filter(payment_model.Payment.order_id == order_id)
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

    return {
        "order": order,
        "items": detailed_items,
        "payments": payments,
    }


# READ BY DATE RANGE
def read_by_date_range(
    db: Session,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
):
    try:
        query = db.query(model.Order)
        if start_date is not None:
            query = query.filter(
                model.Order.order_date >= datetime.combine(start_date, time.min)
            )
        if end_date is not None:
            query = query.filter(
                model.Order.order_date <= datetime.combine(end_date, time.max)
            )
        return query.all()

    except SQLAlchemyError as e:
        error = str(e.__dict__.get("orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error,
        )


# DAILY REVENUE
def daily_revenue(db: Session, target_date: date):
    try:
        start_dt = datetime.combine(target_date, time.min)
        end_dt = datetime.combine(target_date, time.max)

        payments = (
            db.query(payment_model.Payment)
            .join(model.Order, payment_model.Payment.order_id == model.Order.order_id)
            .filter(
                model.Order.order_date >= start_dt,
                model.Order.order_date <= end_dt,
                payment_model.Payment.status.in_(["COMPLETED", "PAID", "completed", "paid"]),
            )
            .all()
        )

        total_revenue = round(sum(float(p.amount) for p in payments), 2)

    except SQLAlchemyError as e:
        error = str(e.__dict__.get("orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error,
        )

    return {
        "date": target_date.isoformat(),
        "total_revenue": total_revenue,
    }


# UPDATE
def update(db: Session, order_id: int, request):
    try:
        order = db.query(model.Order).filter(
            model.Order.order_id == order_id
        )

        if not order.first():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Order not found!",
            )

        update_data = request.model_dump(exclude_unset=True)
        order.update(update_data, synchronize_session=False)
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

    return order.first()


# DELETE
def delete(db: Session, order_id: int):
    try:
        order = db.query(model.Order).filter(
            model.Order.order_id == order_id
        )

        if not order.first():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Order not found!",
            )

        order.delete(synchronize_session=False)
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
