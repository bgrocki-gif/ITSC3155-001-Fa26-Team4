from sqlalchemy.orm import Session
from fastapi import HTTPException, status, Response
from ..models import user as model
from sqlalchemy.exc import SQLAlchemyError


# CREATE
def create(db: Session, request):
    new_user = model.User(
        first_name=request.first_name,
        last_name=request.last_name,
        email=request.email,
        password=request.password,
        role=request.role,
        phone=request.phone,
        address=request.address
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return new_user


# READ ALL
def read_all(db: Session):
    try:
        result = db.query(model.User).all()

    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return result


# READ ONE
def read_one(db: Session, user_id):
    try:
        user = db.query(model.User).filter(
            model.User.user_id == user_id
        ).first()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found!"
            )

    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return user


# UPDATE
def update(db: Session, user_id, request):
    try:
        user = db.query(model.User).filter(
            model.User.user_id == user_id
        )

        if not user.first():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found!"
            )

        update_data = request.model_dump(exclude_unset=True)
        user.update(update_data, synchronize_session=False)
        db.commit()

    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return user.first()


# DELETE
def delete(db: Session, user_id):
    try:
        user = db.query(model.User).filter(
            model.User.user_id == user_id
        )

        if not user.first():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found!"
            )

        user.delete(synchronize_session=False)
        db.commit()

    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
