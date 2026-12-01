from sqlalchemy.orm import Session
from fastapi import HTTPException, status, Response
from ..models import order as model
from sqlalchemy.exc import SQLAlchemyError


# CREATE
def create(db: Session, request):
    new_order = model.Order(
        user_id=request.user_id,
        promo_id=request.promo_id,
        order_date=request.order_date,
        status=request.status,
        order_type=request.order_type,
        total=request.total,
        tracking_number=request.tracking_number
    )

    try:
        db.add(new_order)
        db.commit()
        db.refresh(new_order)

    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return new_order


# READ ALL
def read_all(db: Session):
    try:
        result = db.query(model.Order).all()

    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return result


# READ ONE
def read_one(db: Session, order_id):
    try:
        order = db.query(model.Order).filter(
            model.Order.order_id == order_id
        ).first()

        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Order not found!"
            )

    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return order


# UPDATE
def update(db: Session, order_id, request):
    try:
        order = db.query(model.Order).filter(
            model.Order.order_id == order_id
        )

        if not order.first():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Order not found!"
            )

        update_data = request.model_dump(exclude_unset=True)
        order.update(update_data, synchronize_session=False)
        db.commit()

    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return order.first()


# DELETE
def delete(db: Session, order_id):
    try:
        order = db.query(model.Order).filter(
            model.Order.order_id == order_id
        )

        if not order.first():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Order not found!"
            )

        order.delete(synchronize_session=False)
        db.commit()

    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
