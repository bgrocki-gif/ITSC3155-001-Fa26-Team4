from datetime import date, datetime
from fastapi import HTTPException, Response, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from ..models import promotion as model


def _normalize_date(val):
    if isinstance(val, datetime):
        return val.date()
    return val


# CREATE
def create(db: Session, request):
    new_promotion = model.Promotion(
        promo_code=request.promo_code,
        discount_percent=request.discount_percent,
        expiry_date=request.expiry_date,
    )

    try:
        db.add(new_promotion)
        db.commit()
        db.refresh(new_promotion)

    except SQLAlchemyError as e:
        db.rollback()
        error = str(e.__dict__.get("orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error,
        )

    return new_promotion


# READ ALL
def read_all(db: Session):
    try:
        result = db.query(model.Promotion).all()

    except SQLAlchemyError as e:
        error = str(e.__dict__.get("orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error,
        )

    return result


# READ ACTIVE / NON-EXPIRED
def read_active(db: Session):
    try:
        today = date.today()
        promotions = db.query(model.Promotion).all()
        active = []
        for promo in promotions:
            exp = _normalize_date(promo.expiry_date)
            if exp is None or exp >= today:
                active.append(promo)
        return active

    except SQLAlchemyError as e:
        error = str(e.__dict__.get("orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error,
        )


# VALIDATE CODE
def validate_code(db: Session, promo_code: str):
    try:
        promotion = (
            db.query(model.Promotion)
            .filter(model.Promotion.promo_code == promo_code)
            .first()
        )

        if not promotion:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Promotion not found!",
            )

        exp = _normalize_date(promotion.expiry_date)
        if exp is not None and exp < date.today():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Promotion has expired!",
            )

        return promotion

    except HTTPException:
        raise
    except SQLAlchemyError as e:
        error = str(e.__dict__.get("orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error,
        )


# READ ONE
def read_one(db: Session, promo_id: int):
    try:
        promotion = (
            db.query(model.Promotion)
            .filter(model.Promotion.promo_id == promo_id)
            .first()
        )

        if not promotion:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Promotion not found!",
            )

    except HTTPException:
        raise
    except SQLAlchemyError as e:
        error = str(e.__dict__.get("orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error,
        )

    return promotion


# UPDATE
def update(db: Session, promo_id: int, request):
    try:
        promotion = db.query(model.Promotion).filter(
            model.Promotion.promo_id == promo_id
        )

        if not promotion.first():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Promotion not found!",
            )

        update_data = request.model_dump(exclude_unset=True)
        promotion.update(update_data, synchronize_session=False)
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

    return promotion.first()


# DELETE
def delete(db: Session, promo_id: int):
    try:
        promotion = db.query(model.Promotion).filter(
            model.Promotion.promo_id == promo_id
        )

        if not promotion.first():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Promotion not found!",
            )

        promotion.delete(synchronize_session=False)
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
