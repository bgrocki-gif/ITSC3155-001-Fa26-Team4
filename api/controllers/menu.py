
from sqlalchemy.orm import Session
from fastapi import HTTPException, status, Response
from ..models import menu as model
from sqlalchemy.exc import SQLAlchemyError


# CREATE
def create(db: Session, request):

    new_menu = model.Menu(
        name=request.name
    )

    try:
        db.add(new_menu)
        db.commit()
        db.refresh(new_menu)

    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return new_menu


# READ ALL
def read_all(db: Session):

    try:
        result = db.query(model.Menu).all()

    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return result


# READ ONE
def read_one(db: Session, menu_id):

    try:
        menu = db.query(model.Menu).filter(
            model.Menu.menu_id == menu_id
        ).first()

        if not menu:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Menu not found!"
            )

    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return menu


# UPDATE
def update(db: Session, menu_id, request):

    try:
        menu = db.query(model.Menu).filter(
            model.Menu.menu_id == menu_id
        )

        if not menu.first():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Menu not found!"
            )

        update_data = request.model_dump(exclude_unset=True)

        menu.update(update_data, synchronize_session=False)

        db.commit()

    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return menu.first()


# DELETE
def delete(db: Session, menu_id):

    try:
        menu = db.query(model.Menu).filter(
            model.Menu.menu_id == menu_id
        )

        if not menu.first():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Menu not found!"
            )

        menu.delete(synchronize_session=False)

        db.commit()

    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
