from sqlalchemy.orm import Session
from fastapi import HTTPException, status, Response
from ..models import review as model
from sqlalchemy.exc import SQLAlchemyError


# CREATE
def create(db: Session, request):
    new_review = model.Review(
        user_id=request.user_id,
        order_id=request.order_id,
        rating=request.rating,
        comment=request.comment,
        date=request.date
    )

    try:
        db.add(new_review)
        db.commit()
        db.refresh(new_review)

    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return new_review


# READ ALL
def read_all(db: Session):
    try:
        result = db.query(model.Review).all()

    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return result


# READ ONE
def read_one(db: Session, review_id):
    try:
        review = db.query(model.Review).filter(
            model.Review.review_id == review_id
        ).first()

        if not review:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Review not found!"
            )

    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return review


# UPDATE
def update(db: Session, review_id, request):
    try:
        review = db.query(model.Review).filter(
            model.Review.review_id == review_id
        )

        if not review.first():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Review not found!"
            )

        update_data = request.model_dump(exclude_unset=True)
        review.update(update_data, synchronize_session=False)
        db.commit()

    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return review.first()


# DELETE
def delete(db: Session, review_id):
    try:
        review = db.query(model.Review).filter(
            model.Review.review_id == review_id
        )

        if not review.first():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Review not found!"
            )

        review.delete(synchronize_session=False)
        db.commit()

    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
