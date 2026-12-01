from sqlalchemy.orm import Session
from fastapi import HTTPException, status, Response
from ..models import menu_item_resource as model
from sqlalchemy.exc import SQLAlchemyError


# CREATE
def create(db: Session, request):
    new_record = model.MenuItemResource(
        item_id=request.item_id,
        resource_id=request.resource_id,
        quantity_required=request.quantity_required
    )

    try:
        db.add(new_record)
        db.commit()
        db.refresh(new_record)

    except SQLAlchemyError as e:
        db.rollback()
        error = str(getattr(e, "orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return new_record


# READ ALL
def read_all(db: Session):
    try:
        result = db.query(model.MenuItemResource).all()

    except SQLAlchemyError as e:
        error = str(getattr(e, "orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return result


# READ ONE
def read_one(db: Session, id):
    try:
        record = db.query(model.MenuItemResource).filter(
            model.MenuItemResource.id == id
        ).first()

        if not record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Menu item resource not found!"
            )

    except SQLAlchemyError as e:
        error = str(getattr(e, "orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return record


# UPDATE
def update(db: Session, id, request):
    try:
        record = db.query(model.MenuItemResource).filter(
            model.MenuItemResource.id == id
        )

        if not record.first():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Menu item resource not found!"
            )

        update_data = request.model_dump(exclude_unset=True)
        record.update(update_data, synchronize_session=False)
        db.commit()

    except SQLAlchemyError as e:
        db.rollback()
        error = str(getattr(e, "orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return record.first()


# DELETE
def delete(db: Session, id):
    try:
        record = db.query(model.MenuItemResource).filter(
            model.MenuItemResource.id == id
        )

        if not record.first():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Menu item resource not found!"
            )

        record.delete(synchronize_session=False)
        db.commit()

    except SQLAlchemyError as e:
        db.rollback()
        error = str(getattr(e, "orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)